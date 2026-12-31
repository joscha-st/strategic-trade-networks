"""Robustness measures for the weighted, directed trade layers (part D).

All functions take a weighted adjacency matrix W (rows = exporter i, columns = importer j,
thousand USD) and arrays of node indices, so that the observed layer and the null-model samples
of src/null_models.py are treated in exactly the same way.

    from src.null_models import load_observed
    from src.robustness import exporter_attack, network_state
    g, nodes, W = load_observed("oil_crude")
    order = exporter_attack(W, 10)
    network_state(W, order[:3])      # supply retained S, efficiency E, importers hit
"""

from __future__ import annotations

import hashlib
import json
import os
import zlib
from multiprocessing import get_context
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.sparse import coo_matrix, csr_matrix
from scipy.sparse.csgraph import connected_components, maximum_flow, shortest_path

from src.null_models import NULL_DIR, link_probabilities, load_ensemble, load_fit, load_observed

REL = 0.001  # relevant importers / exporters: at least 0.1% of the layer's trade value
HIT = 0.5  # an importer is "hit" if it loses more than this share of its supply
STEPS = 10  # length of the attack sequence
TOP = 10  # exporters scanned for the connector role
KS = (1, 3, 5)  # attack sizes compared with the null model
SENSITIVITY = (  # label, loss threshold, size threshold of the relevant importers
    ("loss25", 0.25, REL),
    ("loss75", 0.75, REL),
    ("size005", HIT, 0.0005),
    ("size05", HIT, 0.005),
)


# ---------------------------------------------------------------- outcomes after a removal


def harmonic_sum(W: np.ndarray) -> np.ndarray:
    """Inverse shortest-path lengths 1/d_ij with link length 1/w_ij (0 if unreachable)."""
    if not W.any():
        return np.zeros_like(W)
    scale = W.max()
    lengths = np.divide(scale, W, out=np.zeros_like(W), where=W > 0)
    d = shortest_path(lengths, directed=True)
    ok = np.isfinite(d) & (d > 0)
    return np.divide(scale, d, out=np.zeros_like(d), where=ok)


def without(W: np.ndarray, removed) -> tuple[np.ndarray, np.ndarray]:
    keep = np.setdiff1d(np.arange(len(W)), np.asarray(removed, int))
    return W[np.ix_(keep, keep)], keep


def supply_state(W: np.ndarray, removed, hit: float = HIT, rel: float = REL) -> dict:
    """S and the share of relevant importers hit (no path computation)."""
    rest, keep = without(W, removed)
    s_in, received = W.sum(0)[keep], rest.sum(0)
    relevant = s_in >= rel * W.sum()
    lost = 1 - received[relevant] / s_in[relevant]
    return {"S": received.sum() / s_in.sum(), "hit": (lost > hit).mean()}


def network_state(W: np.ndarray, removed, e0: float | None = None) -> dict:
    """Supply retained S, importers hit, and weighted global efficiency E relative to the intact layer."""
    e0 = harmonic_sum(W).sum() if e0 is None else e0
    return {**supply_state(W, removed), "E": harmonic_sum(without(W, removed)[0]).sum() / e0}


# ---------------------------------------------------------------- attack sequences


def exporter_attack(W: np.ndarray, steps: int = STEPS) -> list[int]:
    """Largest exporter to the remaining countries first, recomputed after every removal."""
    rest, order = W.copy(), []
    for _ in range(steps):
        i = int(rest.sum(1).argmax())
        order.append(i)
        rest[i, :] = rest[:, i] = 0
    return order


def scc_curve(A: np.ndarray, order=None) -> np.ndarray:
    """Largest strongly connected component / N after 0..N-1 removals.

    order=None: L07 hub attack, the most connected remaining node (k_in + k_out) is removed next.
    """
    A = (A > 0).astype(np.int32)
    n = len(A)
    alive = np.ones(n, bool)
    k = A.sum(0) + A.sum(1)
    out = np.empty(n)
    for step in range(n):
        idx = np.flatnonzero(alive)
        _, lab = connected_components(
            csr_matrix(A[np.ix_(idx, idx)]), directed=True, connection="strong"
        )
        out[step] = np.bincount(lab).max() / n
        i = idx[k[idx].argmax()] if order is None else order[step]
        alive[i] = False
        k = k - A[i] - A[:, i]
    return out


def critical_fraction(curve: np.ndarray, floor: float = 0.05) -> float:
    """Removed fraction at which the largest SCC falls below `floor` of all countries."""
    return np.argmax(curve < floor) / len(curve)


# ---------------------------------------------------------------- roles of single exporters


def single_removals(W: np.ndarray, candidates=None) -> pd.DataFrame:
    """Supply loss of the others and connectivity loss among the others, per removed exporter."""
    h, s_in, total = harmonic_sum(W), W.sum(0), W.sum()
    candidates = np.flatnonzero(W.sum(1) > 0) if candidates is None else candidates
    rows = {}
    for i in candidates:
        rest, keep = without(W, [i])
        before = h[np.ix_(keep, keep)].sum()
        rows[int(i)] = {
            "supply loss": W[i].sum() / (total - s_in[i]),
            "connectivity loss": 1 - harmonic_sum(rest).sum() / before,
        }
    return pd.DataFrame.from_dict(rows, orient="index")


# ---------------------------------------------------------------- redundancy and dependence


def effective_suppliers(W: np.ndarray, rel: float = REL) -> tuple[np.ndarray, np.ndarray]:
    """Indices of the relevant importers and their effective number of suppliers 1/HHI."""
    s_in = W.sum(0)
    idx = np.flatnonzero((s_in >= rel * W.sum()) & (s_in > 0))
    return idx, 1 / ((W[:, idx] / s_in[idx]) ** 2).sum(0)


def substitution(W: np.ndarray, removed, spare: float) -> float:
    """Supply retained if the remaining exporters can raise their exports by the share `spare`.

    Lost imports are re-ordered only from existing suppliers of the same importer; the best
    possible allocation is a maximum-flow problem. An upper bound: no prices, no delays.
    """
    rest, keep = without(W, removed)
    lost, demand = W.sum(0)[keep] - rest.sum(0), W.sum(0)[keep].sum()
    n, unit = len(keep), demand / 1e8  # integer capacities for the solver
    i, j = np.nonzero(rest)
    cap = np.rint(spare * rest.sum(1) / unit).astype(np.int64)
    need = np.rint(lost / unit).astype(np.int64)
    s, t = 2 * n, 2 * n + 1
    row = np.concatenate([np.full(n, s), i, n + np.arange(n)])
    col = np.concatenate([np.arange(n), n + j, np.full(n, t)])
    val = np.concatenate([cap, np.minimum(cap[i], need[j]), need])
    g = coo_matrix((val.astype(np.int32), (row, col)), shape=(2 * n + 2,) * 2).tocsr()
    g.eliminate_zeros()
    return (rest.sum() + maximum_flow(g, s, t).flow_value * unit) / demand


def indirect_exposure(W: np.ndarray, removed) -> pd.DataFrame:
    """Import share exposed to the removed set, directly and through one intermediary."""
    s_in = W.sum(0)
    d = np.divide(W, s_in, out=np.zeros_like(W), where=s_in > 0)
    from_removed = d[removed].sum(0)
    keep = np.setdiff1d(np.arange(len(W)), removed)
    indirect = (d[np.ix_(keep, keep)] * from_removed[keep, None]).sum(0)
    return pd.DataFrame({"direct": from_removed[keep], "indirect": indirect}, index=keep)


# ---------------------------------------------------------------- observed layer vs null model


def cached(path, compute, *inputs):
    """Load a result table if it was computed from the same inputs, else compute and save it.

    The key covers this module, the null-model checksums and `inputs`, so a change in any of
    them triggers a new computation.
    """
    key = hashlib.sha256()
    for part in (Path(__file__).read_bytes(), (NULL_DIR / "SHA256SUMS").read_bytes()):
        key.update(part)
    key.update(json.dumps(inputs).encode())
    stamp = path.with_suffix(".key")
    if path.exists() and stamp.exists() and stamp.read_text() == key.hexdigest():
        return pd.read_csv(path)
    table = compute()
    table.to_csv(path, index=False, float_format="%.6g")
    stamp.write_text(key.hexdigest())
    return pd.read_csv(path)


def statistics(W: np.ndarray, fixed_order) -> dict:
    """All statistics that are compared with the weighted null models.

    own:   the attack removes this network's own largest exporters (same procedure everywhere)
    fixed: the attack removes the countries that lead the observed ranking
    """
    e0 = harmonic_sum(W).sum()
    out = {}
    for variant, order in (("own", exporter_attack(W, max(KS))), ("fixed", list(fixed_order))):
        for k in KS:
            for m, v in network_state(W, order[:k], e0).items():
                out[f"{m}_{k}_{variant}"] = v
    # sensitivity of the hit share (k = 3, fixed) to its two thresholds
    for label, hit, rel in SENSITIVITY:
        out[f"hit_3_{label}"] = supply_state(W, list(fixed_order)[:3], hit, rel)["hit"]
    _, n_eff = effective_suppliers(W)
    out["n_eff_median"] = np.median(n_eff)
    out["n_eff_below3"] = (n_eff < 3).mean()
    top = np.argsort(-W.sum(1), kind="stable")[:TOP]
    out["max_connectivity_loss"] = single_removals(W, top)["connectivity loss"].max()
    return out


def proportional_means(W: np.ndarray) -> np.ndarray:
    """Expected flows if every importer buys from every exporter in proportion to its size.

    a_i * b_j off the diagonal, scaled iteratively until all observed strengths are met.
    """
    s_out, s_in = W.sum(1), W.sum(0)
    E = np.outer(s_out, s_in)
    np.fill_diagonal(E, 0)
    for _ in range(5000):
        for axis, s in ((1, s_out), (0, s_in)):
            total = E.sum(axis)
            f = np.divide(s, total, out=np.ones_like(s), where=total > 0)
            E *= f[:, None] if axis == 1 else f
        if np.abs(E.sum(1) - s_out).max() < 1e-9 * s_out.max():
            return E
    raise RuntimeError("proportional fit did not converge")


def proportional_sampler(layer: str):
    """Sample i of the proportional null model.

    Links as in the DBCM; the value of a link is exponential with mean E_ij / p_ij, so that
    degrees and strengths are kept on average as in CReMA. Only the rule that spreads the
    trade totals over the links differs: the rule of Cimini et al. (2015, eq. 4), fitted without
    self-loops, with exponential values as in CReMB (Parisi et al. 2020).
    """
    W, fit = load_observed(layer)[2], load_fit(layer, "dbcm")
    P = link_probabilities(fit["x"], fit["y"])
    M = np.divide(proportional_means(W), P, out=np.zeros_like(P), where=P > 0)

    def draw(i: int) -> np.ndarray:
        rng = np.random.default_rng([42, zlib.crc32(layer.encode()), i])
        return (rng.random(P.shape) < P) * rng.exponential(1.0, P.shape) * M

    return draw


def _null_chunk(args) -> list[dict]:
    model, layer, start, stop, order = args
    draw = load_ensemble(layer, "crema").matrix if model == "crema" else proportional_sampler(layer)
    return [
        {"model": model, "layer": layer, "sample": i, **statistics(draw(i), order)}
        for i in range(start, stop)
    ]


def _dbcm_chunk(args) -> np.ndarray:
    layer, start, stop = args
    ens = load_ensemble(layer, "dbcm")
    return np.array([scc_curve(ens.matrix(i)) for i in range(start, stop)])


def _random_chunk(args) -> np.ndarray:
    layer, seed, runs = args
    W, rng = load_observed(layer)[2], np.random.default_rng(seed)
    e0, out = harmonic_sum(W).sum(), []
    for _ in range(runs):
        order = rng.permutation(len(W))
        states = [network_state(W, order[:k], e0) for k in range(STEPS + 1)]
        out.append([[s[m] for m in ("S", "E", "hit")] for s in states])
    return np.array(out)


def _map(fn, tasks):
    # one thread per worker process: several numerical threads in each would slow all of them down
    for var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "MKL_NUM_THREADS"):
        os.environ.setdefault(var, "1")
    with get_context("spawn").Pool(max(1, (os.cpu_count() or 2) - 1)) as pool:
        return pool.map(fn, tasks, chunksize=1)


def null_statistics(orders: dict[str, list[int]], n: int = 400, chunk: int = 50) -> pd.DataFrame:
    """statistics() for n samples of both weighted null models; orders = observed attack order."""
    tasks = [
        (m, l, a, min(a + chunk, n), o)
        for m in ("crema", "proportional") for l, o in orders.items() for a in range(0, n, chunk)
    ]
    return pd.DataFrame([row for part in _map(_null_chunk, tasks) for row in part])


def dbcm_scc_curves(layers, n: int = 400, chunk: int = 50) -> pd.DataFrame:
    """Hub attack on n DBCM samples: mean and 95% range of the largest SCC, and critical fraction."""
    tasks = [(l, a, min(a + chunk, n)) for l in layers for a in range(0, n, chunk)]
    parts, rows = _map(_dbcm_chunk, tasks), []
    for l in layers:
        c = np.concatenate([p for t, p in zip(tasks, parts) if t[0] == l])
        fc = np.array([critical_fraction(x) for x in c])
        lo, hi = np.quantile(c, [0.025, 0.975], axis=0)
        for k in range(c.shape[1]):
            rows.append((l, k / c.shape[1], c[:, k].mean(), lo[k], hi[k], fc.mean(), *np.quantile(fc, [0.025, 0.975])))
    cols = ["layer", "f", "scc_mean", "scc_lo", "scc_hi", "fc_mean", "fc_lo", "fc_hi"]
    return pd.DataFrame(rows, columns=cols)


def random_failures(layers, runs: int = 100, seed: int = 42) -> pd.DataFrame:
    """S, E and hit after 0..STEPS random removals: mean and 5-95% range over the runs."""
    parts, rows = _map(_random_chunk, [(l, seed + i, runs) for i, l in enumerate(layers)]), []
    for l, x in zip(layers, parts):
        for k in range(STEPS + 1):
            for m, name in enumerate(("S", "E", "hit")):
                v = x[:, k, m]
                rows.append((l, k, name, v.mean(), *np.quantile(v, [0.05, 0.95])))
    return pd.DataFrame(rows, columns=["layer", "k", "measure", "mean", "q05", "q95"])


def compare_with_null(observed: pd.DataFrame, null: pd.DataFrame) -> pd.DataFrame:
    """Observed minus null mean, z-score, +1 corrected two-sided Monte Carlo p-value.

    p_BH: Benjamini-Hochberg over the layers within each model and statistic (as in part C).
    """
    rows = []
    for (model, layer), sample in null.groupby(["model", "layer"], sort=False):
        for stat in observed.columns:
            x, o = sample[stat].to_numpy(), observed.loc[layer, stat]
            tol = 1e-12 * max(1.0, abs(o))
            p_up = (1 + (x >= o - tol).sum()) / (len(x) + 1)
            p_lo = (1 + (x <= o + tol).sum()) / (len(x) + 1)
            sd = x.std(ddof=1)
            rows.append(
                {
                    "model": model,
                    "layer": layer,
                    "statistic": stat,
                    "observed": o,
                    "null_mean": x.mean(),
                    "null_sd": sd,
                    "null_q025": np.quantile(x, 0.025),
                    "null_q975": np.quantile(x, 0.975),
                    "delta": o - x.mean(),
                    "z": (o - x.mean()) / sd if sd > 0 else np.nan,
                    "p": min(1.0, 2 * min(p_up, p_lo)),
                    "n": len(x),
                }
            )
    out = pd.DataFrame(rows)
    out["p_BH"] = out.groupby(["model", "statistic"])["p"].transform(_bh)
    return out


def _bh(p: pd.Series) -> pd.Series:
    order = np.argsort(-p.to_numpy())
    ranks = np.arange(len(p), 0, -1)
    adj = np.minimum.accumulate(p.to_numpy()[order] * len(p) / ranks)
    out = np.empty(len(p))
    out[order] = np.minimum(adj, 1)
    return pd.Series(out, index=p.index)
