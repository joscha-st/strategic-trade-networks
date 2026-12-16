"""Paths, fitting, sampling and loading for the DBCM and CReMA null-model ensembles.

File layout (see README):

    network_gml/observed/{layer}_{year}.gml                          observed layer
    network_gml/null_models/{model}/{layer}_{year}_{model}_fit.npz    fitted parameters
    network_gml/null_models/{model}/{layer}_{year}_{model}_n{n}.npz   the n samples

An ensemble file holds all samples as one concatenated edge list:

    nodes    (N,)    ISO3 codes; edge indices refer to this order (active nodes only)
    offsets  (n+1,)  sample i is edges offsets[i]:offsets[i+1]
    src, dst (E,)    int16 node indices (exporter -> importer)
    w        (E,)    float32 trade value in thousand USD (CReMA only)

Typical use:

    from src.null_models import load_ensemble
    ens = load_ensemble("oil_crude", "crema")
    g = ens.to_digraph(0)          # sample 0 as nx.DiGraph, nodes and attributes as observed
    A = ens.matrix(0)              # sample 0 as dense N x N array, node order ens.nodes
"""

from __future__ import annotations

import contextlib
import hashlib
import io
import zlib
from dataclasses import dataclass, field
from pathlib import Path

import networkx as nx
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
GML_DIR = ROOT / "network_gml"
OBS_DIR = GML_DIR / "observed"
NULL_DIR = GML_DIR / "null_models"
MODELS = ("dbcm", "crema")

UNIT_FIT = 1000.0  # fit in USD (GML weights are thousand USD): the solver's tolerance is absolute


# ---------------------------------------------------------------- paths


def observed_path(layer: str, year: int = 2024) -> Path:
    return OBS_DIR / f"{layer}_{year}.gml"


def fit_path(layer: str, model: str, year: int = 2024) -> Path:
    return NULL_DIR / model / f"{layer}_{year}_{model}_fit.npz"


def ensemble_path(layer: str, model: str, year: int = 2024, n: int = 400) -> Path:
    return NULL_DIR / model / f"{layer}_{year}_{model}_n{n}.npz"


def sample_seed(base_seed: int, layer: str, model: str, year: int) -> int:
    """Seed per (layer, model, year), independent of the order in which layers are run."""
    return int(
        np.random.SeedSequence(
            [base_seed, zlib.crc32(f"{layer}_{year}_{model}".encode())]
        ).generate_state(1)[0]
    )


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# ---------------------------------------------------------------- observed


def load_observed(layer: str, year: int = 2024, drop_isolates: bool = True):
    """Return (graph, nodes, W) with W the weighted adjacency matrix in thousand USD."""
    g = nx.read_gml(observed_path(layer, year))
    if drop_isolates:
        g = g.subgraph([v for v in g if g.degree(v) > 0]).copy()
    nodes = list(g)
    W = nx.to_numpy_array(g, nodelist=nodes, weight="weight")
    return g, nodes, W


def marginals(W: np.ndarray) -> dict[str, np.ndarray]:
    A = W > 0
    return {"k_out": A.sum(1), "k_in": A.sum(0), "s_out": W.sum(1), "s_in": W.sum(0)}


# ---------------------------------------------------------------- fitting


def _quiet(fn, *args, **kw):
    # NEMtropy prints the solution error; keep the notebook output readable
    with contextlib.redirect_stdout(io.StringIO()):
        return fn(*args, **kw)


def link_probabilities(x: np.ndarray, y: np.ndarray) -> np.ndarray:
    """DBCM: p_ij = x_i y_j / (1 + x_i y_j), no self-loops."""
    xy = np.outer(x, y)
    P = xy / (1 + xy)
    np.fill_diagonal(P, 0.0)
    return P


def fit_dbcm(W: np.ndarray) -> dict:
    from NEMtropy import DirectedGraph

    G = DirectedGraph(adjacency=(W > 0).astype(float))
    _quiet(
        G.solve_tool,
        model="dcm_exp",
        method="newton",
        initial_guess="degrees_minor",
        max_steps=1000,
    )
    return {
        "x": np.asarray(G.x, float),
        "y": np.asarray(G.y, float),
        "solver_error": float(G.error),
    }


def fit_crema(W: np.ndarray) -> dict:
    """CReMA with the DBCM as binary step, fitted in USD; b_out, b_in are returned per thousand USD."""
    from NEMtropy import DirectedGraph

    G = DirectedGraph(adjacency=W * UNIT_FIT)
    _quiet(
        G.solve_tool,
        model="crema",
        method="newton",
        initial_guess="strengths_minor",
        adjacency="dcm_exp",
        method_adjacency="newton",
        initial_guess_adjacency="degrees_minor",
        max_steps=1000,
    )
    row, col, p = G.adjacency_crema
    return {
        "x": np.asarray(G.x, float),
        "y": np.asarray(G.y, float),
        "b_out": np.asarray(G.b_out, float) * UNIT_FIT,  # 1/USD -> 1/(thousand USD)
        "b_in": np.asarray(G.b_in, float) * UNIT_FIT,
        "solver_error": float(G.error),
        "_nemtropy_p": (row.astype(int), col.astype(int), p),  # for checking only, not saved
    }


def mean_weights(P: np.ndarray, b_out: np.ndarray, b_in: np.ndarray) -> np.ndarray:
    """Conditional mean weight 1/(b_out_i + b_in_j) where p_ij > 0, else 0 (thousand USD)."""
    M = np.zeros_like(P)
    i, j = np.nonzero(P)
    M[i, j] = 1.0 / (b_out[i] + b_in[j])
    return M


def expected_marginals(P: np.ndarray, M: np.ndarray | None = None) -> dict[str, np.ndarray]:
    out = {"k_out": P.sum(1), "k_in": P.sum(0)}
    if M is not None:
        out |= {"s_out": (P * M).sum(1), "s_in": (P * M).sum(0)}
    return out


def save_fit(path: Path, nodes, layer: str, year: int, model: str, params: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    arrays = {k: v for k, v in params.items() if not k.startswith("_")}
    np.savez_compressed(
        path,
        nodes=np.array(nodes, dtype=str),
        layer=layer,
        year=year,
        model=model,
        weight_unit="thousand USD",
        **arrays,
    )


def load_fit(layer: str, model: str, year: int = 2024) -> dict:
    with np.load(fit_path(layer, model, year)) as f:
        return {k: f[k] for k in f.files}


# ---------------------------------------------------------------- sampling


def sample(P: np.ndarray, n: int, seed: int, M: np.ndarray | None = None) -> dict:
    """Draw n independent graphs: links ~ Bernoulli(p_ij); if M is given, weights ~ Exp(mean M_ij)."""
    rng = np.random.default_rng(seed)
    src, dst, w, offsets = [], [], [], [0]
    for _ in range(n):
        i, j = np.nonzero(rng.random(P.shape) < P)
        src.append(i.astype(np.int16))
        dst.append(j.astype(np.int16))
        if M is not None:
            w.append(rng.exponential(M[i, j]).astype(np.float32))
        offsets.append(offsets[-1] + i.size)
    out = {
        "src": np.concatenate(src),
        "dst": np.concatenate(dst),
        "offsets": np.asarray(offsets, np.int64),
    }
    if M is not None:
        out["w"] = np.concatenate(w)
    return out


def save_ensemble(path: Path, nodes, layer: str, year: int, model: str, seed: int, samples: dict):
    path.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(
        path,
        nodes=np.array(nodes, dtype=str),
        layer=layer,
        year=year,
        model=model,
        seed=np.uint64(seed),
        weight_unit="thousand USD",
        **samples,
    )


# ---------------------------------------------------------------- loading


@dataclass
class Ensemble:
    layer: str
    year: int
    model: str
    seed: int
    nodes: np.ndarray
    offsets: np.ndarray
    src: np.ndarray
    dst: np.ndarray
    w: np.ndarray | None  # None for the DBCM
    _observed: nx.DiGraph | None = field(default=None, init=False, repr=False)

    def __len__(self) -> int:
        return self.offsets.size - 1

    @property
    def weighted(self) -> bool:
        return self.w is not None

    def edges(self, i: int):
        """Sample i as (src, dst, w) index arrays; w is None for the DBCM."""
        a, b = self.offsets[i], self.offsets[i + 1]
        return self.src[a:b], self.dst[a:b], (self.w[a:b] if self.weighted else None)

    def matrix(self, i: int) -> np.ndarray:
        """Sample i as a dense N x N array: weights (CReMA) or 0/1 (DBCM)."""
        s, d, w = self.edges(i)
        A = np.zeros((self.nodes.size,) * 2)
        A[s, d] = 1.0 if w is None else w
        return A

    def marginals(self) -> dict[str, np.ndarray]:
        """Degrees (and strengths) of every sample: arrays of shape (n_samples, N)."""
        n, N = len(self), self.nodes.size
        sample_id = np.repeat(np.arange(n), np.diff(self.offsets))
        out = {
            "k_out": np.bincount(sample_id * N + self.src, minlength=n * N).reshape(n, N),
            "k_in": np.bincount(sample_id * N + self.dst, minlength=n * N).reshape(n, N),
        }
        if self.weighted:
            w = self.w.astype(np.float64)
            out["s_out"] = np.bincount(sample_id * N + self.src, w, n * N).reshape(n, N)
            out["s_in"] = np.bincount(sample_id * N + self.dst, w, n * N).reshape(n, N)
        return out

    @property
    def observed(self) -> nx.DiGraph:
        """The observed layer (incl. isolated countries), read once from its GML file."""
        if self._observed is None:
            self._observed = nx.read_gml(observed_path(self.layer, self.year))
        return self._observed

    def to_digraph(self, i: int, template: nx.DiGraph | str | None = "observed") -> nx.DiGraph:
        """Sample i as nx.DiGraph with ISO3 node labels and edge attribute "weight" (CReMA).

        template decides the nodes:
        - "observed" (default): all nodes of the observed layer, isolated countries
          included, with their attributes (iso3, code, name), like the observed GML file;
        - an nx.DiGraph: its nodes and node attributes;
        - None: only the countries with trade in the layer (ens.nodes), no attributes.
        """
        if isinstance(template, str):
            if template != "observed":
                raise ValueError(f'template must be "observed", a graph or None, not {template!r}')
            template = self.observed
        g = nx.DiGraph()
        if template is None:
            g.add_nodes_from(self.nodes.tolist())
        else:
            missing = set(self.nodes.tolist()) - set(template)
            if missing:
                raise ValueError(f"template lacks nodes of the ensemble: {sorted(missing)}")
            g.add_nodes_from(template.nodes(data=True))
        s, d, w = self.edges(i)
        u, v = self.nodes[s].tolist(), self.nodes[d].tolist()
        if w is None:
            g.add_edges_from(zip(u, v))
        else:
            g.add_weighted_edges_from(zip(u, v, w.astype(float).tolist()))
        return g

    def to_gml(self, i: int, path: Path, template: nx.DiGraph | str | None = "observed") -> None:
        """Write sample i as GML; template as in to_digraph."""
        nx.write_gml(self.to_digraph(i, template), path)


def load_ensemble(layer: str, model: str, year: int = 2024, n: int = 400) -> Ensemble:
    with np.load(ensemble_path(layer, model, year, n)) as f:
        return Ensemble(
            layer=str(f["layer"]),
            year=int(f["year"]),
            model=str(f["model"]),
            seed=int(f["seed"]),
            nodes=f["nodes"],
            offsets=f["offsets"],
            src=f["src"],
            dst=f["dst"],
            w=f["w"] if "w" in f.files else None,
        )
