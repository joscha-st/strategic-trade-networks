"""Global-structure metrics of the trade layers and their tests against the null models (part A).

Every metric takes a dense matrix in the node order of the layer's ensemble (rows = exporter i,
columns = importer j, thousand USD), so the observed layer and every null-model sample are treated
in exactly the same way. Binary metrics are tested against the DBCM, weighted metrics against
CReMA and the proportional model of src/robustness.py.

    from src.global_structure import load_layers, null_loop, significance_table
    OBS, ENS, PROP, _ = load_layers(layers, region_of)
    res, _ = null_loop(OBS, ENS, PROP)
    ZT = significance_table(res)
"""

from __future__ import annotations

import subprocess
import time

import matplotlib.pyplot as plt
import networkx as nx
import numpy as np
import pandas as pd
from scipy import stats

import src.robustness as rb
from src.null_models import MODELS, NULL_DIR, ROOT, load_ensemble, load_observed, marginals, sha256

PROP_SAMPLES = 400  # proportional samples per layer, i = 0, ..., 399 (the same as part D's)
DIRS = [("out", "in"), ("out", "out"), ("in", "in"), ("in", "out")]
DIR_LABEL = [f"({x},{y})" for x, y in DIRS]
TYPES = ["in", "out", "cyc", "mid"]
TYPE_LABEL = ["in", "out", "cycle", "middleman", "total"]
BT_PARTS = ["SCC", "IN", "OUT", "other", "isolated"]
SCC, IN, OUT, OTHER, ISO = range(len(BT_PARTS))
WEIGHTED_MODELS = ["crema", "proportional"]
MODEL_LABEL = {"dbcm": "DBCM", "crema": "CReMA", "proportional": "proportional"}
LABELS = {  # the same as part D (analysis_robustness.ipynb)
    "all_goods": "All goods",
    "oil_crude": "Crude oil",
    "oil_refined": "Refined products",
    "semi_polysilicon": "Polysilicon",
    "semi_wafers": "Wafers",
    "semi_equipment": "Chip equipment",
    "semi_chips": "Chips",
    "semi_upstream": "Chip inputs (combined)",
    "def_military": "Military goods",
    "def_ammunition_explosives": "Ammunition, explosives",
}
REGION_COLUMNS = ["iso3", "name", "region_code", "region", "source", "note"]
COLOR_FAMILIES = ["Greys", "Oranges", "Blues", "Greens", "Purples", "Reds"]


# ---------------------------------------------------------------- inputs


def fingerprint() -> list[str]:
    """Commit, SHA-256 of the inputs, and the ensemble files checked against SHA256SUMS."""

    def git(*args):
        return subprocess.run(
            ["git", *args], cwd=ROOT, capture_output=True, text=True, check=True
        ).stdout.strip()

    dirty = git("status", "--porcelain").splitlines()
    sums = [line.split(maxsplit=1) for line in (NULL_DIR / "SHA256SUMS").read_text().splitlines()]
    bad = [rel for digest, rel in sums if sha256(NULL_DIR / rel) != digest]
    if bad:
        raise RuntimeError(f"checksum mismatch: {bad}")
    files = ["network_gml/layers.csv", "network_gml/regions_wb.csv", "src/robustness.py"]
    return [
        f"commit {git('rev-parse', 'HEAD')}"
        + (f" ({len(dirty)} uncommitted changes)" if dirty else " (clean)"),
        "sha256 " + ", ".join(f"{f.rsplit('/', 1)[1]} {sha256(ROOT / f)[:16]}" for f in files),
        f"ensembles: {len(sums)} of {len(sums)} files match SHA256SUMS",
    ]


def read_regions(path) -> tuple[pd.Series, dict]:
    """World Bank region of every ISO3 code, and the region names in the order of region_code."""
    regions = pd.read_csv(path, keep_default_na=False)
    if regions.columns.tolist() != REGION_COLUMNS:
        raise ValueError(f"unexpected columns in regions_wb.csv: {regions.columns.tolist()}")
    dups = regions.loc[regions["iso3"].duplicated(), "iso3"].tolist()
    if dups:
        raise ValueError(f"ISO3 codes listed twice in regions_wb.csv: {dups}")
    if (regions[["iso3", "region_code", "region"]] == "").any().any():
        raise ValueError("rows without ISO3 code or region in regions_wb.csv")
    names_per_code = regions.groupby("region_code")["region"].unique()
    if (names_per_code.str.len() != 1).any():
        raise ValueError("a region_code has more than one region name")
    names = {c: names_per_code[c][0] for c in sorted(names_per_code.index)}
    return regions.set_index("iso3")["region_code"], names


def load_layers(layers: pd.DataFrame, region_of: pd.Series):
    """Observed matrices, ensembles and proportional samplers of every layer, with their checks.

    Checks: every node has a region; the ensembles' node set equals the active countries
    (degree > 0) and both ensembles use the same order; the proportional sampler reads the same
    matrix; links, active countries and value agree with layers.csv.
    """
    OBS, ENS, PROP, rows = {}, {}, {}, []
    for layer in layers.index:
        g, all_nodes, _ = load_observed(layer, drop_isolates=False)
        no_region = sorted(set(all_nodes) - set(region_of.index))
        if no_region:
            raise ValueError(f"{layer}: nodes without a region: {no_region}")
        active = [v for v in all_nodes if g.degree(v) > 0]
        ens = {model: load_ensemble(layer, model) for model in MODELS}
        for model, e in ens.items():
            if sorted(e.nodes.tolist()) != sorted(active):
                raise ValueError(
                    f"{layer}/{model}: ensemble nodes differ from the active countries"
                )
        if not np.array_equal(ens["dbcm"].nodes, ens["crema"].nodes):
            raise ValueError(f"{layer}: DBCM and CReMA list the nodes in different orders")
        nodes = ens["dbcm"].nodes.tolist()
        W = nx.to_numpy_array(g, nodelist=nodes, weight="weight")
        if np.any(np.diag(W) != 0) or np.any(W < 0):
            raise ValueError(f"{layer}: self-loops or negative weights")
        OBS[layer] = {
            "nodes": nodes,
            "n_all": len(all_nodes),
            "W": W,
            "A": (W > 0).astype(float),
            "region": region_of.loc[nodes].to_numpy(),
        }
        ENS[layer] = ens
        _, prop_nodes, prop_W = load_observed(layer)  # what rb.proportional_sampler reads
        if prop_nodes != nodes or not np.array_equal(prop_W, W):
            raise ValueError(f"{layer}: the proportional model reads another matrix or node order")
        draw = rb.proportional_sampler(layer)
        x0 = draw(0)
        if x0.shape != W.shape or np.any(np.diag(x0) != 0) or np.any(x0 < 0):
            raise ValueError(f"{layer}: proportional sample 0 is not an N x N matrix without loops")
        PROP[layer] = draw
        rows.append(
            {
                "layer": layer,
                "active": len(nodes),
                "links": int((W > 0).sum()),
                "value (bn USD)": W.sum() / 1e6,
                "samples": (len(ens["dbcm"]), len(ens["crema"]), PROP_SAMPLES),
            }
        )
    check = pd.DataFrame(rows).set_index("layer")
    agree = (
        (check["active"] == layers["active nodes"])
        & (check["links"] == layers["edges"])
        & np.isclose(check["value (bn USD)"], layers["total value (bn USD)"], rtol=5e-4)
    )
    if not agree.all():
        raise ValueError(f"layers disagree with layers.csv: {agree[~agree].index.tolist()}")
    return OBS, ENS, PROP, check


def layer_styles(layers: pd.DataFrame) -> tuple[dict, dict]:
    """One colour family per industry, a shade per layer; alternative layers dashed."""
    industries = list(dict.fromkeys(layers["industry"]))
    if len(industries) > len(COLOR_FAMILIES):
        raise ValueError("more industries than colour families")
    color, ls = {}, {}
    for industry, family in zip(industries, COLOR_FAMILIES):
        members = layers.index[layers["industry"] == industry]
        shades = np.linspace(0.9, 0.45, len(members)) if len(members) > 1 else [0.6]
        for layer, shade in zip(members, shades):
            color[layer] = plt.get_cmap(family)(shade)
            ls[layer] = "--" if "alternative" in layers.loc[layer, "stage"] else "-"
    return color, ls


# ---------------------------------------------------------------- metrics


def degrees(M: np.ndarray):
    """In- and out-degree (src.null_models.marginals) and reciprocated degree k_rec."""
    m = marginals(M)
    B = M > 0
    return m["k_in"], m["k_out"], (B & B.T).sum(1)


def to_digraph(M: np.ndarray) -> nx.DiGraph:
    """Nodes 0..N-1 in the order of ens.nodes, edge attribute "weight" = M_ij."""
    return nx.from_numpy_array(M, create_using=nx.DiGraph)


def reciprocity_weighted(W: np.ndarray) -> float:
    """r = sum min(w_ij, w_ji) / W (Squartini et al. 2013, eqs. 1, 8)."""
    return np.minimum(W, W.T).sum() / W.sum()


def degree_assortativity(G: nx.DiGraph) -> dict:
    """Pearson correlation over links of k^x (source) and k^y (target), four direction pairs."""
    return {(x, y): nx.degree_assortativity_coefficient(G, x=x, y=y) for x, y in DIRS}


def strength_assortativity(W: np.ndarray, method: str) -> dict:
    """The same with strengths, each link once: Spearman (main) or raw Pearson (cross-check)."""
    corr = {"spearman": stats.spearmanr, "pearson": stats.pearsonr}[method]
    src, dst = np.nonzero(W)
    m = marginals(W)
    s = {"in": m["s_in"], "out": m["s_out"]}
    return {(x, y): corr(s[x][src], s[y][dst]).statistic for x, y in DIRS}


def directed_clustering(M: np.ndarray, weighted: bool, normalise: bool = True) -> dict:
    """Fagiolo (2007) in, out, cycle, middleman and total clustering.

    Weighted numerators use (w_ij / W)^(1/3) with the graph's own W; denominators use the binary
    degrees. Returns node values c, counts t and T, the average over defined countries C, their
    number N_def, the zero-convention average C_zero and the pattern fractions f (Fagiolo eq. 18).
    """
    A = (M > 0).astype(float)
    if weighted:
        X = np.cbrt(M / M.sum()) if normalise else np.cbrt(M)
    else:
        X = A
    X2 = X @ X
    S = X + X.T
    t = {
        "in": (X * X2).sum(0),  # (X^T X^2)_ii
        "out": (X2 * X).sum(1),  # (X^2 X^T)_ii
        "cyc": (X2 * X.T).sum(1),  # (X^3)_ii
        "mid": ((X @ X.T) * X.T).sum(1),  # (X X^T X)_ii
        "tot": ((S @ S) * S).sum(1) / 2,  # (X + X^T)^3_ii / 2
    }
    k_in, k_out, k_rec = degrees(M)
    k_tot = k_in + k_out
    T = {
        "in": k_in * (k_in - 1),
        "out": k_out * (k_out - 1),
        "cyc": k_in * k_out - k_rec,
        "mid": k_in * k_out - k_rec,
        "tot": k_tot * (k_tot - 1) - 2 * k_rec,
    }
    n = M.shape[0]
    res = {"t": t, "T": T, "c": {}, "C": {}, "N_def": {}, "C_zero": {}, "f": {}}
    for key in t:
        ok = T[key] > 0
        c = np.full(n, np.nan)
        c[ok] = t[key][ok] / T[key][ok]
        res["c"][key] = c
        res["N_def"][key] = int(ok.sum())
        res["C"][key] = c[ok].mean() if ok.any() else np.nan
        res["C_zero"][key] = c[ok].sum() / n
    has_triangle = t["tot"] > 0
    for key in TYPES:
        frac = t[key][has_triangle] / t["tot"][has_triangle]
        res["f"][key] = frac.mean() if has_triangle.any() else np.nan
    return res


def bowtie(G: nx.DiGraph, M: np.ndarray, names) -> tuple[np.ndarray, int]:
    """Bow-tie label of every country (SCC, IN, OUT, other, isolated) and the number of size ties.

    The core is the largest strongly connected component; a tie is broken by the larger total of
    M over the component, then by the alphabetically first ISO3 code.
    """
    n = M.shape[0]
    B = M > 0
    comps = [sorted(c) for c in nx.strongly_connected_components(G)]
    size = max(len(c) for c in comps)
    tied = [c for c in comps if len(c) == size]
    total = M.sum(0) + M.sum(1)
    core = min(tied, key=lambda c: (-total[c].sum(), min(names[i] for i in c)))
    lab = np.full(n, OTHER)
    lab[B.sum(0) + B.sum(1) == 0] = ISO
    lab[sorted(nx.descendants(G, core[0]))] = OUT
    lab[sorted(nx.ancestors(G, core[0]))] = IN
    lab[core] = SCC
    return lab, len(tied) - 1


def bowtie_value_shares(W: np.ndarray, lab: np.ndarray) -> dict:
    """phi_XY = W(X -> Y) / W for SCC>SCC, IN>SCC and SCC>OUT."""
    H = np.eye(len(BT_PARTS))[lab]
    F = H.T @ W @ H / W.sum()
    return {"SCC>SCC": F[SCC, SCC], "IN>SCC": F[IN, SCC], "SCC>OUT": F[SCC, OUT]}


def theil(x) -> float:
    """T = ln N - H(p), with H the Shannon entropy of the shares (scipy.stats.entropy)."""
    return np.log(np.size(x)) - stats.entropy(x)


def theil_decomposition(x, groups, codes) -> pd.DataFrame:
    """T = sum_g s_g T_g (within) + sum_g s_g ln(s_g / (N_g / N)) (between), one row per region."""
    x, groups = np.asarray(x, float), np.asarray(groups)
    if np.any(x <= 0):
        raise ValueError("theil_decomposition expects positive values (active countries)")
    unknown = set(groups) - set(codes)
    if unknown:
        raise ValueError(f"unknown groups: {unknown}")
    N, X = x.size, x.sum()
    rows = []
    for g in codes:
        m = groups == g
        n_g = int(m.sum())
        if n_g == 0:
            rows.append(
                {"region": g, "N_g": 0, "s_g": 0.0, "T_g": np.nan, "within": 0.0, "between": 0.0}
            )
            continue
        s_g, T_g = x[m].sum() / X, theil(x[m])
        rows.append(
            {
                "region": g,
                "N_g": n_g,
                "s_g": s_g,
                "T_g": T_g,
                "within": s_g * T_g,
                "between": s_g * np.log(s_g / (n_g / N)),
            }
        )
    return pd.DataFrame(rows).set_index("region")


def ccdf(x) -> tuple[np.ndarray, np.ndarray]:
    """Empirical P(X >= x) at each distinct value of x."""
    x = np.sort(np.asarray(x, float))
    values, first = np.unique(x, return_index=True)
    return values, 1 - first / x.size


def top_share(x, n: int) -> float:
    """Share of the total held by the n largest values."""
    return np.sort(x)[::-1][:n].sum() / x.sum()


def mean_cbrt_link(W: np.ndarray) -> float:
    """Mean of (w_ij / W)^(1/3) over the links."""
    w = W[W > 0]
    return np.cbrt(w / W.sum()).mean()


# ---------------------------------------------------------------- null-model loop


def binary_metrics(A: np.ndarray, names, z_in, z_out) -> dict:
    """Reciprocity, degree assortativity, clustering and bow-tie shares of a 0/1 matrix."""
    G = to_digraph(A)
    out = {"r_b": nx.reciprocity(G)}
    for (x, y), r in degree_assortativity(G).items():
        out[f"deg_assort {x},{y}"] = r
    cl = directed_clustering(A, weighted=False)
    for key in [*TYPES, "tot"]:
        out[f"C {key}"] = cl["C"][key]
        out[f"C_zero {key}"] = cl["C_zero"][key]
        out[f"N_def {key}"] = cl["N_def"][key]
    for key in TYPES:
        out[f"f {key}"] = cl["f"][key]
    lab, ties = bowtie(G, A, names)
    for i, part in enumerate(BT_PARTS):
        out[f"bt {part}"] = (lab == i).mean()
    out["bt IN_free"] = ((lab == IN) & ~z_in).mean()
    out["bt OUT_free"] = ((lab == OUT) & ~z_out).mean()
    out["bt ties"] = ties
    return out


def weighted_metrics(W: np.ndarray, names) -> dict:
    """Weighted reciprocity, strength assortativity, clustering and bow-tie value shares."""
    out = {"r_w": reciprocity_weighted(W)}
    for (x, y), r in strength_assortativity(W, "spearman").items():
        out[f"str_assort {x},{y}"] = r
    for (x, y), r in strength_assortativity(W, "pearson").items():
        out[f"str_pearson {x},{y}"] = r
    cl = directed_clustering(W, weighted=True)
    for key in [*TYPES, "tot"]:
        out[f"Cw {key}"] = cl["C"][key]
        out[f"Cw_zero {key}"] = cl["C_zero"][key]
    for key in TYPES:
        out[f"fw {key}"] = cl["f"][key]
    lab, ties = bowtie(to_digraph(W), W, names)
    for flow, v in bowtie_value_shares(W, lab).items():
        out[f"phi {flow}"] = v
    out["btw SCC"] = (lab == SCC).mean()
    out["btw ties"] = ties
    return out


def null_matrices(ENS: dict, PROP: dict, layer: str, model: str):
    """The 400 samples of a model as dense matrices."""
    if model == "dbcm" or model == "crema":
        e = ENS[layer][model]
        return (e.matrix(i) for i in range(len(e)))
    return (PROP[layer](i) for i in range(PROP_SAMPLES))


def null_loop(OBS: dict, ENS: dict, PROP: dict) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Every metric on the observed layer (sample -1) and its samples, as one tidy table."""
    records, runtime = [], []
    for layer in OBS:
        t_layer = time.perf_counter()
        W, A, names = OBS[layer]["W"], OBS[layer]["A"], OBS[layer]["nodes"]
        k_in, k_out, _ = degrees(W)
        z_in, z_out = k_in == 0, k_out == 0
        obs = binary_metrics(A, names, z_in, z_out) | weighted_metrics(W, names)
        records += [(layer, "observed", -1, m, v) for m, v in obs.items()]
        for i, M in enumerate(null_matrices(ENS, PROP, layer, "dbcm")):
            records += [
                (layer, "dbcm", i, m, v) for m, v in binary_metrics(M, names, z_in, z_out).items()
            ]
        t_dbcm = time.perf_counter()
        for model in WEIGHTED_MODELS:
            for i, M in enumerate(null_matrices(ENS, PROP, layer, model)):
                records += [(layer, model, i, m, v) for m, v in weighted_metrics(M, names).items()]
        runtime.append(
            {
                "layer": layer,
                "DBCM (s)": t_dbcm - t_layer,
                "weighted (s)": time.perf_counter() - t_dbcm,
            }
        )
    res = pd.DataFrame(records, columns=["layer", "model", "sample", "metric", "value"])
    return res, pd.DataFrame(runtime).set_index("layer")


def constraint_check(OBS: dict, ENS: dict) -> pd.DataFrame:
    """Sample mean of every degree and strength against the observed value, per layer and model."""
    rows = []
    for layer in OBS:
        obs_m = marginals(OBS[layer]["W"])
        for model in MODELS:
            for key, samples in ENS[layer][model].marginals().items():
                x, mean = obs_m[key], samples.mean(0)
                se = samples.std(0, ddof=1) / np.sqrt(samples.shape[0])
                pos = x > 0
                rows.append(
                    {
                        "layer": layer,
                        "model": model,
                        "constraint": key,
                        "max rel. error": (np.abs(mean[pos] - x[pos]) / x[pos]).max(),
                        "max standardised error": (np.abs(mean - x)[se > 0] / se[se > 0]).max(),
                        "zeros kept": bool(np.all(mean[~pos] == 0)),
                    }
                )
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- significance


def zscore(obs: float, samples) -> dict:
    """Delta, z, null mean and SD, percentile, 2.5-97.5 % band and two-sided Monte Carlo p.

    p = min(1, 2 min(p_up, p_lo)) with the +1 correction; a sample within 1e-12 max(1, |obs|)
    counts as a tie (as in part D). NaN samples are left out. z is undefined if the null SD is
    at rounding level.
    """
    s = np.asarray(samples, float)
    v = s[~np.isnan(s)]
    n = v.size
    out = {"obs": obs, "n_valid": n}
    if n < 2 or np.isnan(obs):
        return out | dict.fromkeys(["mean", "sd", "delta", "z", "p", "pct", "lo", "hi"], np.nan)
    mean, sd = v.mean(), v.std(ddof=1)
    spread = sd > 1e-12 * max(1.0, abs(mean))
    tol = 1e-12 * max(1.0, abs(obs))
    p_up = (1 + (v >= obs - tol).sum()) / (n + 1)
    p_lo = (1 + (v <= obs + tol).sum()) / (n + 1)
    lo, hi = np.percentile(v, [2.5, 97.5])
    return out | {
        "mean": mean,
        "sd": sd,
        "delta": obs - mean,
        "z": (obs - mean) / sd if spread else np.nan,
        "p": min(1.0, 2 * min(p_up, p_lo)),
        "pct": stats.percentileofscore(v, obs, kind="mean"),
        "lo": lo,
        "hi": hi,
    }


def bh(p: pd.Series) -> pd.Series:
    """Benjamini-Hochberg (scipy.stats.false_discovery_control) over the values that exist."""
    out, ok = p.copy(), p.notna()
    if ok.any():
        out[ok] = stats.false_discovery_control(p[ok].to_numpy(), method="bh")
    return out


def with_flags(zt: pd.DataFrame) -> pd.DataFrame:
    """p_BH within model x metric, sig = p_BH < 0.05, and robust on weighted rows.

    robust: significant against both weighted models with the same sign of Delta (missing if
    either p is).
    """
    zt = zt.drop(columns=["p_BH", "sig", "robust"], errors="ignore")
    zt["p_BH"] = zt.groupby(level=["model", "metric"])["p"].transform(bh)
    zt["sig"] = zt["p_BH"] < 0.05
    c, q = (zt.xs(m, level="model") for m in WEIGHTED_MODELS)
    both = c.index.intersection(q.index)
    c, q = c.loc[both], q.loc[both]
    rob = (c["sig"] & q["sig"] & (np.sign(c["delta"]) == np.sign(q["delta"]))).astype("boolean")
    rob[c["p"].isna().to_numpy() | q["p"].isna().to_numpy()] = pd.NA
    weighted = zt.index.get_level_values("model").isin(WEIGHTED_MODELS)
    zt["robust"] = pd.array(rob.reindex(zt.index.droplevel("model")).to_numpy(), dtype="boolean")
    zt.loc[~weighted, "robust"] = pd.NA
    return zt


def significance_table(res: pd.DataFrame) -> pd.DataFrame:
    """One row per (layer, metric, model): binary metrics vs DBCM, weighted vs both weighted models."""
    binary = res.loc[res["model"] == "dbcm", "metric"].unique().tolist()
    weighted = res.loc[res["model"] == "crema", "metric"].unique().tolist()
    if set(res.loc[res["model"] == "proportional", "metric"]) != set(weighted):
        raise ValueError("CReMA and the proportional model have different metrics")
    obs_value = res[res["model"] == "observed"].set_index(["layer", "metric"])["value"]
    null_values = {
        key: g["value"].to_numpy()
        for key, g in res[res["model"] != "observed"].groupby(["layer", "model", "metric"])
    }
    return with_flags(
        pd.DataFrame(
            [
                {"layer": layer, "metric": m, "model": model}
                | zscore(obs_value[layer, m], null_values[layer, model, m])
                for layer in res["layer"].unique()
                for model in ["dbcm", *WEIGHTED_MODELS]
                for m in (binary if model == "dbcm" else weighted)
            ]
        ).set_index(["layer", "metric", "model"])
    )


def compare_part_d(res: pd.DataFrame, zt: pd.DataFrame) -> float:
    """Largest difference of p, p_BH, Delta and z from rb.compare_with_null on r_b and r_w."""
    worst = 0.0
    for metric, models in (("r_b", ["dbcm"]), ("r_w", WEIGHTED_MODELS)):
        sub = res[res["metric"] == metric].rename(columns={"value": metric})
        if sub[metric].isna().any():
            raise ValueError(f"{metric} has NaN samples")
        observed = sub[sub["model"] == "observed"].set_index("layer")[[metric]]
        null = sub[sub["model"].isin(models)][["model", "layer", metric]]
        ref = rb.compare_with_null(observed, null).set_index(["layer", "statistic", "model"])
        ours = zt.loc[ref.index]
        for col in ["p", "p_BH", "delta", "z"]:
            worst = max(worst, np.abs(ours[col] - ref[col]).max())
    return worst


def loop_report(res: pd.DataFrame, zt: pd.DataFrame, n_layers: int) -> dict:
    """Counts for the loop's sanity line: undefined z, size ties, NaN samples, short BH families."""
    aux = "ties|N_def|isolated"
    undefined = zt[zt["z"].isna() & ~zt.index.get_level_values("metric").str.contains(aux)]
    equal = (undefined["obs"] - undefined["mean"]).abs() <= 1e-12 * np.maximum(
        1, undefined["obs"].abs()
    )
    n_p = (
        zt[~zt.index.get_level_values("metric").str.contains(aux)]
        .groupby(level=["model", "metric"])["p"]
        .count()
    )
    return {
        "undefined z, obs = constant null": int(equal.sum()),
        "undefined z, obs differs": int((~equal).sum()),
        "graphs with a tied core": int(
            (res["metric"].isin(["bt ties", "btw ties"]) & (res["value"] > 0)).sum()
        ),
        "NaN samples": int(res["value"].isna().sum()),
        "BH families with fewer layers": int((n_p < n_layers).sum()),
    }


def link_diagnostic(res, OBS, ENS, PROP) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Mean cube-rooted link m of observed and null graphs, and z of C~* / m^3 against each model.

    Returns the per-layer table and the new rows `Cw/m3 <type>` for the significance table.
    """
    obs_value = res[res["model"] == "observed"].set_index(["layer", "metric"])["value"]
    rows, diag = [], []
    for layer in OBS:
        m_obs = mean_cbrt_link(OBS[layer]["W"])
        row = {"layer": layer, "m obs": m_obs}
        for model in WEIGHTED_MODELS:
            lab = MODEL_LABEL[model]
            m_null = np.array([mean_cbrt_link(M) for M in null_matrices(ENS, PROP, layer, model)])
            row |= {
                f"m {lab}": m_null.mean(),
                f"z of m, {lab}": zscore(m_obs, m_null)["z"],
                f"(m obs / m {lab})^3": (m_obs / m_null.mean()) ** 3,
            }
            samples = res[(res["layer"] == layer) & (res["model"] == model)].pivot(
                index="sample", columns="metric", values="value"
            )
            for t in [*TYPES, "tot"]:
                zr = zscore(
                    obs_value[layer, f"Cw {t}"] / m_obs**3,
                    samples[f"Cw {t}"].to_numpy() / m_null**3,
                )
                diag.append({"layer": layer, "metric": f"Cw/m3 {t}", "model": model} | zr)
        rows.append(row)
    return (
        pd.DataFrame(rows).set_index("layer"),
        pd.DataFrame(diag).set_index(["layer", "metric", "model"]),
    )


def scc_non_isolated(res: pd.DataFrame) -> pd.DataFrame:
    """Rows `bt SCC non-isolated`: observed SCC share vs SCC / (1 - isolated) of each DBCM sample."""
    obs_value = res[res["model"] == "observed"].set_index(["layer", "metric"])["value"]
    dbcm = res[res["model"] == "dbcm"].pivot_table(
        index=["layer", "sample"], columns="metric", values="value"
    )
    rows = []
    for layer in res["layer"].unique():
        s = dbcm.loc[layer]
        zr = zscore(obs_value[layer, "bt SCC"], (s["bt SCC"] / (1 - s["bt isolated"])).to_numpy())
        rows.append({"layer": layer, "metric": "bt SCC non-isolated", "model": "dbcm"} | zr)
    return pd.DataFrame(rows).set_index(["layer", "metric", "model"])


def models_of(zt: pd.DataFrame, metric: str) -> list[str]:
    """The null models a metric is tested against, DBCM first."""
    present = zt.xs(metric, level="metric").index.unique("model")
    return [m for m in ["dbcm", *WEIGHTED_MODELS] if m in present]


def ztab(zt: pd.DataFrame, metrics, column: str = "z", model: str | None = None) -> pd.DataFrame:
    """Layers x metrics table of one column; default model DBCM (binary) or CReMA (weighted)."""
    layers = zt.index.unique("layer")
    return (
        pd.DataFrame(
            {
                m: zt.xs((m, model or models_of(zt, m)[0]), level=["metric", "model"])[column]
                for m in metrics
            }
        )
        .loc[layers]
        .rename_axis(columns="metric")
    )


def is_true(x) -> bool:
    """A nullable flag as bool (missing = False)."""
    return bool(x) if pd.notna(x) else False


def zflag(row) -> str:
    """z with * (p_BH < 0.05) and † (robust); undef. if the null has no spread."""
    if np.isnan(row["z"]):
        return "undef."
    marks = ("*" if row["sig"] else "") + ("†" if is_true(row.get("robust")) else "")
    return f"{row['z']:+.2f}{marks}"


# ---------------------------------------------------------------- descriptive tables


def overview_table(OBS: dict, layers: pd.DataFrame) -> pd.DataFrame:
    """Size, density, value, zero degrees and undefined clustering coefficients per layer."""
    rows = []
    for layer in OBS:
        W = OBS[layer]["W"]
        N, L = W.shape[0], int((W > 0).sum())
        n_all = OBS[layer]["n_all"]
        k_in, k_out, k_rec = degrees(W)
        rows.append(
            {
                "layer": layer,
                "industry": layers.loc[layer, "industry"],
                "N active": N,
                "L": L,
                "density (all nodes)": L / (n_all * (n_all - 1)),
                "density (active)": L / (N * (N - 1)),
                "value (bn USD)": W.sum() / 1e6,
                "k_in = 0": int((k_in == 0).sum()),
                "k_out = 0": int((k_out == 0).sum()),
                "undef. c_in": int((k_in < 2).sum()),
                "undef. c_out": int((k_out < 2).sum()),
                "undef. c_cyc, c_mid": int((k_in * k_out - k_rec <= 0).sum()),
            }
        )
    return pd.DataFrame(rows).set_index("layer")


def heterogeneity_table(OBS: dict) -> pd.DataFrame:
    """Per side (out, in): active countries, degree and strength range, top-5 and top-10 % shares."""
    rows = []
    for layer in OBS:
        m = marginals(OBS[layer]["W"])
        row = {"layer": layer}
        for side in ("out", "in"):
            k, s = m[f"k_{side}"], m[f"s_{side}"]
            k, s = k[k > 0], s[s > 0]
            row |= {
                f"N {side}": s.size,
                f"k_{side} max": int(k.max()),
                f"k_{side} median": np.median(k),
                f"k_{side} decades": np.log10(k.max() / k.min()),
                f"s_{side} max (bn)": s.max() / 1e6,
                f"s_{side} median (m)": np.median(s) / 1e3,
                f"s_{side} decades": np.log10(s.max() / s.min()),
                f"top-5 {side}": top_share(s, 5),
                f"top-10% {side}": top_share(s, int(np.ceil(0.1 * s.size))),
            }
        rows.append(row)
    return pd.DataFrame(rows).set_index("layer")


def theil_tables(OBS: dict, codes) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Theil index per side with effective numbers and its region decomposition."""
    theil_rows, region_rows = [], []
    for layer in OBS:
        W = OBS[layer]["W"]
        row = {"layer": layer}
        for side, x_all in (("exp", W.sum(1)), ("imp", W.sum(0))):
            pos = x_all > 0
            x = x_all[pos]
            p = x / x.sum()
            dec = theil_decomposition(x, OBS[layer]["region"][pos], codes)
            T = theil(x)
            row |= {
                f"N {side}": x.size,
                f"T {side}": T,
                f"N e^-T {side}": x.size * np.exp(-T),
                f"1/HHI {side}": 1 / (p**2).sum(),
                f"between {side}": dec["between"].sum(),
                f"within {side}": dec["within"].sum(),
                f"between share {side}": dec["between"].sum() / T,
            }
            region_rows.append(dec.reset_index().assign(layer=layer, side=side))
        theil_rows.append(row)
    return pd.DataFrame(theil_rows).set_index("layer"), pd.concat(region_rows, ignore_index=True)


def theil_all_countries(OBS: dict, gs10: pd.DataFrame) -> pd.DataFrame:
    """Theil over all 226 countries (non-participants add zeros) against the active countries."""
    rows = []
    for layer in OBS:
        W, n_all = OBS[layer]["W"], OBS[layer]["n_all"]
        for side, x in (("exp", W.sum(1)), ("imp", W.sum(0))):
            N = int((x > 0).sum())
            T_all = theil(np.concatenate([x, np.zeros(n_all - x.size)]))
            rows.append(
                {
                    "layer": layer,
                    "side": side,
                    "N": N,
                    "T (active)": gs10.loc[layer, f"T {side}"],
                    "T (all)": T_all,
                    "difference": T_all - gs10.loc[layer, f"T {side}"],
                    "ln(n_all / N)": np.log(n_all / N),
                }
            )
    return pd.DataFrame(rows).set_index(["side", "layer"])


UPSTREAM = ["semi_polysilicon", "semi_wafers", "semi_equipment"]
UNION = "semi_upstream"


def _verdict(comp, union) -> str:
    lo, hi = min(comp), max(comp)
    if union < lo or union > hi:
        return "differs from all"
    eq = comp[UPSTREAM.index("semi_equipment")]
    others = [c for k, c in zip(UPSTREAM, comp) if k != "semi_equipment"]
    if np.sign(union) == np.sign(eq) and abs(union - eq) < min(abs(union - c) for c in others):
        return "follows equipment"
    return "within the range"


def upstream_comparison(zt, gs10, overview) -> tuple[pd.DataFrame, pd.DataFrame]:
    """semi_upstream against its three components, with a verdict per metric.

    differs from all: outside the components' range; follows equipment: same sign as equipment
    and closer to it than to the other two; otherwise within the range. Also returns the weighted
    metrics whose verdict differs between the two weighted models.
    """
    cw = [f"Cw {t}" for t in TYPES]
    cb = [f"C {t}" for t in TYPES]
    weighted_rows = {}
    for model in WEIGHTED_MODELS:
        lab = MODEL_LABEL[model]
        r, mean = ztab(zt, ["r_w"], "obs")["r_w"], ztab(zt, ["r_w"], "mean", model)["r_w"]
        weighted_rows |= {
            f"rho weighted, {lab}": ((r - mean) / (1 - mean), ("r_w", model)),
            **{
                f"z Cw {t}, {lab}": (ztab(zt, [c], "z", model)[c], (c, model))
                for c, t in zip(cw, TYPE_LABEL)
            },
            f"z r_s(out,in), {lab}": (
                ztab(zt, ["str_assort out,in"], "z", model)["str_assort out,in"],
                ("str_assort out,in", model),
            ),
        }
    rows_def = {
        "T exp": (gs10["T exp"], None),
        "T imp": (gs10["T imp"], None),
        "between share exp": (gs10["between share exp"], None),
        "between share imp": (gs10["between share imp"], None),
        **weighted_rows,
        "z r_b": (ztab(zt, ["r_b"])["r_b"], ("r_b", "dbcm")),
        **{f"z C {lab}": (ztab(zt, [c])[c], (c, "dbcm")) for c, lab in zip(cb, TYPE_LABEL)},
        "z SCC share": (ztab(zt, ["bt SCC"])["bt SCC"], ("bt SCC", "dbcm")),
    }
    rows = []
    for name, (s, key) in rows_def.items():
        comp = [s[c] for c in UPSTREAM]
        if key is None:
            sig = "–"
        else:
            flag = "sig" if key[1] == "dbcm" else "robust"
            sig = ", ".join(
                LABELS[k] for k in [*UPSTREAM, UNION] if is_true(zt.loc[(k, *key), flag])
            )
            sig = sig or "none"
        rows.append(
            {
                "metric": name,
                **dict(zip(UPSTREAM, comp)),
                UNION: s[UNION],
                "verdict": _verdict(comp, s[UNION]),
                "significant": sig,
            }
        )
    context = {
        "density, active (by construction)": overview["density (active)"],
        "SCC share (by construction)": ztab(zt, ["bt SCC"], "obs")["bt SCC"],
    }
    for name, s in context.items():
        rows.append(
            {
                "metric": name,
                **{c: s[c] for c in UPSTREAM},
                UNION: s[UNION],
                "verdict": "context only",
                "significant": "–",
            }
        )
    table = pd.DataFrame(rows).set_index("metric")
    by_model = (
        table.loc[list(weighted_rows)]
        .assign(
            model=[n.rsplit(", ", 1)[1] for n in weighted_rows],
            metric=[n.rsplit(", ", 1)[0] for n in weighted_rows],
        )
        .pivot(index="metric", columns="model", values="verdict")
    )
    return table, by_model[by_model.nunique(axis=1) > 1]


def changed(zt: pd.DataFrame, main, alt) -> pd.DataFrame:
    """(layer, metric) whose flag differs between two conventions, or flagged with opposite Delta.

    The flag is sig for binary and robust for weighted metrics.
    """
    out = []
    for m, a in zip(main, alt):
        models = models_of(zt, m)
        flag = "sig" if models == ["dbcm"] else "robust"
        for layer in zt.index.unique("layer"):
            x, y = zt.loc[(layer, m, models[0])], zt.loc[(layer, a, models[0])]
            fx, fy = is_true(x[flag]), is_true(y[flag])
            if fx != fy or (fx and np.sign(x["delta"]) != np.sign(y["delta"])):
                zs = [
                    " / ".join(zflag(zt.loc[(layer, k, model)]) for model in models) for k in (m, a)
                ]
                out.append((layer, m, *zs))
    return pd.DataFrame(out, columns=["layer", "metric", "z main", "z alternative"])


# ---------------------------------------------------------------- figures


def zgrid(ax, zt: pd.DataFrame, rows, labels, layers: pd.DataFrame, vmax: float = 10):
    """Grid of z for metrics or (metric, model) pairs against the layers.

    Colour clipped at +-vmax; z printed in each cell: black if significant, bold if robust, grey
    otherwise; n/a if the null has no spread. Thick line after the baseline, thin between industries.
    """
    order = layers.index.tolist()
    keys = [r if isinstance(r, tuple) else (r, models_of(zt, r)[0]) for r in rows]
    cell = [zt.xs(k, level=["metric", "model"]).loc[order] for k in keys]
    Z = np.array([c["z"].to_numpy(float) for c in cell])
    sig = np.array([c["sig"].to_numpy(bool) for c in cell])
    robust = np.array([[is_true(x) for x in c["robust"]] for c in cell])
    cmap = plt.get_cmap("RdBu_r").with_extremes(bad="0.85")
    im = ax.imshow(
        np.ma.masked_invalid(np.clip(Z, -vmax, vmax)),
        cmap=cmap,
        vmin=-vmax,
        vmax=vmax,
        aspect="auto",
    )
    for i, j in np.ndindex(Z.shape):
        if np.isnan(Z[i, j]):
            ax.text(j, i, "n/a", ha="center", va="center", fontsize=7, color="0.4")
            continue
        ax.text(
            j,
            i,
            f"{Z[i, j]:.1f}",
            ha="center",
            va="center",
            fontsize=7,
            fontweight="bold" if robust[i, j] else "normal",
            color=("white" if abs(Z[i, j]) > 0.6 * vmax else "black") if sig[i, j] else "0.55",
        )
    ax.set_xticks(range(len(order)), [LABELS[layer] for layer in order], rotation=40, ha="right")
    ax.set_yticks(range(len(keys)), labels)
    industry = layers["industry"].tolist()
    n_base = int((layers["industry"] == "baseline").sum())
    for i in range(1, len(order)):
        if industry[i] != industry[i - 1]:
            ax.axvline(i - 0.5, color="black", lw=2.5 if i == n_base else 0.8)
    return im


def null_band(ax, zt: pd.DataFrame, metric: str, label: str, colors: dict):
    """Observed value against the null mean and 2.5-97.5 % band of each model, per layer.

    The observed marker is filled if significant (binary) or robust (weighted).
    """
    models = models_of(zt, metric)
    order = zt.index.unique("layer").tolist()
    y = np.arange(len(order))[::-1]
    single = len(models) == 1
    for model, dy in zip(models, [0.0] if single else [0.17, -0.17]):
        t = zt.xs((metric, model), level=["metric", "model"]).loc[order]
        colour = "0.75" if single else {"crema": "C1", "proportional": "C2"}[model]
        ax.hlines(
            y + dy,
            t["lo"],
            t["hi"],
            color=colour,
            lw=7 if single else 5,
            alpha=1 if single else 0.5,
            label=f"{MODEL_LABEL[model]} 2.5–97.5 %",
        )
        ax.scatter(
            t["mean"],
            y + dy,
            marker="|",
            color="black" if single else colour,
            s=120,
            zorder=3,
            label=f"{MODEL_LABEL[model]} mean",
        )
    flag = ztab(zt, [metric], "sig" if single else "robust")[metric]
    filled = [is_true(x) for x in flag]
    ax.scatter(
        ztab(zt, [metric], "obs")[metric],
        y,
        c=[colors[layer] if f else "white" for layer, f in zip(order, filled)],
        edgecolors="black",
        s=45,
        zorder=4,
        label="observed (filled: " + ("significant)" if single else "robust)"),
    )
    ax.set_yticks(y, [LABELS[layer] for layer in order])
    ax.set_xlabel(label)
    ax.grid(axis="x", alpha=0.3)


def theil_split(axes, gs10: pd.DataFrame, regdec: pd.DataFrame, region_names: dict):
    """One panel per side: between-region part (dark grey) + within part of each region."""
    order = gs10.index.tolist()
    region_color = {c: plt.get_cmap("tab10")(i) for i, c in enumerate(region_names)}
    for ax, side in zip(axes, ("exp", "imp")):
        y = np.arange(len(order))[::-1]
        d = regdec[regdec["side"] == side].set_index(["layer", "region"])
        between = gs10.loc[order, f"between {side}"].to_numpy()
        ax.barh(y, between, color="0.3", label="between regions")
        left = between.copy()
        for g, name in region_names.items():
            w = np.array([d.loc[(layer, g), "within"] for layer in order])
            ax.barh(y, w, left=left, color=region_color[g], label=f"within {g} ({name})")
            left += w
        for k, yy in enumerate(y):
            ax.text(
                left[k] + 0.03,
                yy,
                f"{gs10.loc[order[k], f'between share {side}']:.0%}",
                va="center",
                fontsize=7,
            )
        ax.set_yticks(y, [LABELS[layer] for layer in order])
        ax.set_xlabel(
            f"Theil index T ({'exporters' if side == 'exp' else 'importers'}); label = between share"
        )
        ax.grid(axis="x", alpha=0.3)
    handles, labels = axes[0].get_legend_handles_labels()
    axes[0].figure.legend(
        handles, labels, fontsize=8, ncol=4, loc="upper center", bbox_to_anchor=(0.5, 0.02)
    )


# ---------------------------------------------------------------- validation


def validate(OBS: dict, codes) -> pd.DataFrame:
    """188 checks of the metric functions, in three groups.

    toy: graphs with hand-computed answers.
      - Reciprocity: directed 3-cycle r_b = 0; 0<->1, 1->2 gives r_b = 2/3; r of w01 = 4,
        w10 = 1, w12 = 5 is 2 min(4, 1) / 10 = 0.2.
      - 3-cycle 0->1->2->0: c_in, c_out undefined (k = 1), c_cyc = 1, c_mid = 0, c_tot = 0.5;
        all three nodes form the SCC.
      - Transitive triple 0->1, 0->2, 1->2: c_out(0) = 0.5, c_in(2) = 0.5, c_mid(1) = 1,
        c_cyc(1) = 0, f_out(0) = 1. Weights 1, 8, 27 without normalisation: c~_out(0) = 6/2 = 3;
        with W = 36: (6/36)/2 = 1/12.
      - Bow-tie on 7 nodes: core cycle 1->2->3->1 (weight 1), IN node 0 (0->1, 10), OUT node 4
        (3->4, 5), tendril 5 (0->5, 2), isolated node 6; phi = 3/20, 10/20, 5/20.
      - Tie-break: two 2-cycles {0,1} (weight 1) and {2,3} (weight 5) joined by 1->2; {2,3} is
        the core, also after reversing the node order.
      - Theil: equal values give 0, one country holding everything among 10 gives ln 10.
      - zscore: percentile of 2 among 1, 2, 2, 3 is 50; z undefined for a rounding-level spread;
        p of 5 among 1, 2, 3, 4 is 0.4; a near-tie counts (p of 3 among 1, 1, 1, 1, 3 + 2e-15
        is 2/3).
    formula / networkx (observed layers): nx.reciprocity = L_rec / L; nx degree assortativity =
      Pearson of k^x (source) and k^y (target) over the links (Foster eq. 1); strength Pearson =
      nx with weight; Theil entropy form = mean-ratio form; binary total c^D_i = nx.clustering;
      weighted total c^D_i = nx.clustering(weight) x max(w) / W.
    identity (observed layers): the four types sum to the total (binary and weighted); on a
      symmetric matrix the four types are equal; weighted clustering of a 0/1 matrix without
      W-normalisation = binary; bow-tie labels do not depend on the node order; within + between
      = T; N e^-T >= 1/HHI.
    """
    checks = []

    def check(group, name, value, expected, tol=1e-9):
        value, expected = np.asarray(value, float), np.asarray(expected, float)
        ok = value.shape == expected.shape and np.allclose(
            value, expected, rtol=tol, atol=tol, equal_nan=True
        )
        diff = (
            np.nanmax(np.abs(value - expected))
            if value.shape == expected.shape and value.size
            else np.nan
        )
        checks.append({"group": group, "check": name, "max |diff|": diff, "ok": bool(ok)})

    def mat(n, edges):
        M = np.zeros((n, n))
        for i, j, *w in edges:
            M[i, j] = w[0] if w else 1.0
        return M

    nan = np.nan
    cyc3 = mat(3, [(0, 1), (1, 2), (2, 0)])
    cl = directed_clustering(cyc3, weighted=False)
    check("toy", "3-cycle r_b", nx.reciprocity(to_digraph(cyc3)), 0)
    check(
        "toy",
        "r_b of 0<->1, 1->2",
        nx.reciprocity(to_digraph(mat(3, [(0, 1), (1, 0), (1, 2)]))),
        2 / 3,
    )
    check(
        "toy",
        "r of w01=4, w10=1, w12=5",
        reciprocity_weighted(mat(3, [(0, 1, 4), (1, 0, 1), (1, 2, 5)])),
        0.2,
    )
    check("toy", "3-cycle c_cyc", cl["c"]["cyc"], [1, 1, 1])
    check("toy", "3-cycle c_mid", cl["c"]["mid"], [0, 0, 0])
    check("toy", "3-cycle c_in, c_out undefined", [cl["N_def"]["in"], cl["N_def"]["out"]], [0, 0])
    check("toy", "3-cycle c_tot", cl["c"]["tot"], [0.5, 0.5, 0.5])
    check("toy", "3-cycle bow-tie", bowtie(to_digraph(cyc3), cyc3, list("abc"))[0], [SCC] * 3)

    tri = mat(3, [(0, 1), (0, 2), (1, 2)])
    cl = directed_clustering(tri, weighted=False)
    check("toy", "transitive c_out", cl["c"]["out"], [0.5, nan, nan])
    check("toy", "transitive c_in", cl["c"]["in"], [nan, nan, 0.5])
    check("toy", "transitive c_mid", cl["c"]["mid"], [nan, 1, nan])
    check("toy", "transitive c_cyc", cl["c"]["cyc"], [nan, 0, nan])
    check("toy", "transitive f_out of node 0", cl["t"]["out"][0] / cl["t"]["tot"][0], 1)
    triw = mat(3, [(0, 1, 1.0), (0, 2, 8.0), (1, 2, 27.0)])
    check(
        "toy",
        "weighted c_out, no normalisation",
        directed_clustering(triw, True, normalise=False)["c"]["out"][0],
        3,
    )
    check(
        "toy",
        "weighted c_out, W-normalised",
        directed_clustering(triw, True)["c"]["out"][0],
        1 / 12,
    )

    bt = mat(7, [(1, 2, 1), (2, 3, 1), (3, 1, 1), (0, 1, 10), (3, 4, 5), (0, 5, 2)])
    lab, ties = bowtie(to_digraph(bt), bt, list("abcdefg"))
    check("toy", "bow-tie labels", lab, [IN, SCC, SCC, SCC, OUT, OTHER, ISO])
    check("toy", "bow-tie ties", ties, 0)
    check(
        "toy",
        "bow-tie value shares",
        list(bowtie_value_shares(bt, lab).values()),
        [3 / 20, 10 / 20, 5 / 20],
    )

    tie = mat(4, [(0, 1, 1), (1, 0, 1), (2, 3, 5), (3, 2, 5), (1, 2, 1)])
    lab, ties = bowtie(to_digraph(tie), tie, list("abcd"))
    check("toy", "tie-break by strength", lab, [IN, IN, SCC, SCC])
    check("toy", "tie counted", ties, 1)
    rev = tie[::-1, ::-1]
    lab_rev, _ = bowtie(to_digraph(rev), rev, list("dcba"))
    check("toy", "tie-break after reversing node order", lab_rev[::-1], lab)

    check("toy", "Theil of equal values", theil(np.ones(10)), 0)
    check("toy", "Theil, one country holds all (N=10)", theil([1.0] + [0.0] * 9), np.log(10))
    check("toy", "percentile of 2 among 1, 2, 2, 3", zscore(2.0, [1.0, 2.0, 2.0, 3.0])["pct"], 50)
    check(
        "toy",
        "z undefined for rounding-level spread",
        np.isnan(zscore(1.0, [1.0, 1.0 + 4e-16, 1.0 - 2e-16])["z"]),
        True,
    )
    check("toy", "p of 5 among 1, 2, 3, 4", zscore(5.0, [1.0, 2.0, 3.0, 4.0])["p"], 0.4)
    check(
        "toy",
        "p of 3 among 1, 1, 1, 1, 3 + 2e-15 (near-tie)",
        zscore(3.0, [1.0, 1.0, 1.0, 1.0, 3.0 + 2e-15])["p"],
        2 / 3,
    )

    for layer in OBS:
        W, A, names = OBS[layer]["W"], OBS[layer]["A"], OBS[layer]["nodes"]
        G = nx.from_numpy_array(W, create_using=nx.DiGraph)
        n = W.shape[0]
        k_in, k_out, k_rec = degrees(A)
        check(
            "formula",
            f"{layer}: nx.reciprocity = L_rec / L",
            nx.reciprocity(G),
            k_rec.sum() / A.sum(),
        )
        src, dst = np.nonzero(A)
        k = {"in": k_in, "out": k_out}
        ref = [np.corrcoef(k[x][src], k[y][dst])[0, 1] for x, y in DIRS]
        check(
            "formula",
            f"{layer}: nx degree assortativity = Foster eq. 1",
            list(degree_assortativity(G).values()),
            ref,
        )
        ref = [nx.degree_assortativity_coefficient(G, x=x, y=y, weight="weight") for x, y in DIRS]
        own = strength_assortativity(W, "pearson")
        check(
            "networkx",
            f"{layer}: strength Pearson = nx with weight",
            list(own.values()),
            ref,
            tol=1e-7,
        )
        for x in (W.sum(1), W.sum(0)):
            x = x[x > 0]
            ratio = x / x.mean()
            check(
                "formula",
                f"{layer}: Theil entropy form = mean ratio form",
                theil(x),
                np.mean(ratio * np.log(ratio)),
            )

        cb = directed_clustering(A, weighted=False)
        nxc = nx.clustering(G)
        check(
            "networkx",
            f"{layer}: binary total c^D_i",
            np.nan_to_num(cb["c"]["tot"]),
            [nxc[i] for i in range(n)],
        )
        cw = directed_clustering(W, weighted=True)
        nxw = nx.clustering(G, weight="weight")
        check(
            "networkx",
            f"{layer}: weighted total c^D_i x max(w)/W",
            np.nan_to_num(cw["c"]["tot"]),
            np.array([nxw[i] for i in range(n)]) * W.max() / W.sum(),
            tol=1e-7,
        )
        check(
            "identity",
            f"{layer}: binary types sum to total",
            sum(cb["t"][k] for k in TYPES),
            cb["t"]["tot"],
        )
        check(
            "identity",
            f"{layer}: weighted types sum to total",
            sum(cw["t"][k] for k in TYPES),
            cw["t"]["tot"],
            tol=1e-7,
        )
        sym = directed_clustering(((A + A.T) > 0).astype(float), weighted=False)["c"]
        check(
            "identity",
            f"{layer}: symmetric matrix, four types equal",
            [sym["out"], sym["cyc"], sym["mid"]],
            [sym["in"]] * 3,
        )
        c01 = directed_clustering(A, weighted=True, normalise=False)["c"]
        check(
            "identity",
            f"{layer}: weighted on 0/1 without W = binary",
            [c01[k] for k in [*TYPES, "tot"]],
            [cb["c"][k] for k in [*TYPES, "tot"]],
        )
        lab, _ = bowtie(G, A, names)
        rev = A[::-1, ::-1]
        lab_rev, _ = bowtie(to_digraph(rev), rev, names[::-1])
        check("identity", f"{layer}: bow-tie invariant to node order", lab_rev[::-1], lab)
        for side, x_all in (("exp", W.sum(1)), ("imp", W.sum(0))):
            pos = x_all > 0
            x = x_all[pos]
            dec = theil_decomposition(x, OBS[layer]["region"][pos], codes)
            check(
                "identity",
                f"{layer} {side}: within + between = T",
                dec[["within", "between"]].to_numpy().sum(),
                theil(x),
            )
            p = x / x.sum()
            checks.append(
                {
                    "group": "identity",
                    "check": f"{layer} {side}: N e^-T >= 1/HHI",
                    "max |diff|": np.nan,
                    "ok": bool(len(x) * np.exp(-theil(x)) >= 1 / (p**2).sum() - 1e-9),
                }
            )

    rng = np.random.default_rng(0)
    x, grp = rng.lognormal(0, 2, 50), rng.choice(list(codes), 50)
    dec = theil_decomposition(x, grp, codes)
    check(
        "identity",
        "random vector: within + between = T",
        dec[["within", "between"]].to_numpy().sum(),
        theil(x),
    )
    return pd.DataFrame(checks)
