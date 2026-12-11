import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

D = Path(sys.argv[1])
iso = dict(pd.read_csv(D / "country_codes_V202601.csv")[["country_code", "country_iso3"]].values)
prod = pd.read_csv(D / "product_codes_HS22_V202601.csv", dtype=str).code
G = {
    "crude": ["270900"],
    "refined": [c for c in prod if c.startswith("2710")],
    "lng": ["271111"],
    "pipegas": ["271121"],
    "re_metal": ["280530"],
    "re_cerium": ["284610"],
    "re_comp": ["284690"],
    "thorium_ores": ["261220"],
    "minerals_nec": ["253090"],
    "magnets": ["850511"],
    "polysi": ["280461"],
    "wafers": ["381800"],
    "solar": ["854142", "854143"],
}
ALL = {c for v in G.values() for c in v}
Y = {}
for y in [2022, 2024]:
    df = pd.read_csv(D / f"BACI_HS22_Y{y}_V202601.csv", usecols=["i", "j", "k", "v"], dtype={"k": str})
    df["k"] = df.k.str.zfill(6)
    df = df[df.k.isin(ALL)]
    df["g"] = df.k.map({c: g for g, v in G.items() for c in v})
    df["i"], df["j"] = df.i.map(iso), df.j.map(iso)
    Y[y] = df

d = Y[2024]
imp = d.pivot_table(index="j", columns="g", values="v", aggfunc="sum", fill_value=0) / 1e6
exp = d.pivot_table(index="i", columns="g", values="v", aggfunc="sum", fill_value=0) / 1e6
idx = imp.index.union(exp.index)
imp, exp = imp.reindex(idx, fill_value=0), exp.reindex(idx, fill_value=0)


def sp(a, b, mask=None):
    m = (a > 0) | (b > 0) if mask is None else mask
    return spearmanr(a[m], b[m]).correlation


print("=== OIL: refining dependency")
print("Spearman crude imports vs refined exports:", round(sp(imp.crude, exp.refined), 2))
print("Spearman crude imports vs refined imports:", round(sp(imp.crude, imp.refined), 2))
top_ref = exp.refined.nlargest(10)
print("top refined exporters: crude imports / refined exports, crude exports")
for c, v in top_ref.items():
    print(f"  {c}: refined exp {v:.0f} bn, crude imp {imp.crude[c]:.0f} bn, crude exp {exp.crude[c]:.0f} bn")
share_top10_ref_from_crude_importers = top_ref[[c for c in top_ref.index if imp.crude[c] > 0.5 * top_ref[c]]].sum() / exp.refined.sum()
print("share of world refined exports from top-10 exporters that import crude >= half of their product exports:", round(share_top10_ref_from_crude_importers, 2))
# importers without crude imports: how many countries depend on product imports only
prod_only = imp[(imp.refined > 0.1) & (imp.crude < 0.01)]
print("countries importing >0.1 bn refined but no crude:", len(prod_only), "of", int((imp.refined > 0.1).sum()), "; their share of refined imports:", round(prod_only.refined.sum() / imp.refined.sum(), 2))
both = imp[(imp.refined > 0.1) & (imp.crude > 0.1)]
print("countries importing both >0.1 bn:", len(both))

print("=== OIL: LNG as substitute")
print("Spearman crude imports vs LNG imports:", round(sp(imp.crude, imp.lng), 2))
print("Spearman crude exports vs LNG exports:", round(sp(exp.crude, exp.lng), 2))
ce, le = set(exp.index[exp.crude > 1]), set(exp.index[exp.lng > 1])
print("exporters >1bn crude:", len(ce), "LNG:", len(le), "both:", len(ce & le), sorted(ce & le))
d22 = Y[2022]
imp22 = d22.pivot_table(index="j", columns="g", values="v", aggfunc="sum", fill_value=0).reindex(idx, fill_value=0) / 1e6
m = (imp.crude + imp22.crude > 1) & (imp.lng + imp22.lng > 1)
dc, dl = (imp.crude - imp22.crude)[m], (imp.lng - imp22.lng)[m]
print("countries importing both (>1bn in 2022+2024):", int(m.sum()), "Spearman of changes 2022-24 crude vs LNG imports:", round(spearmanr(dc, dl).correlation, 2))
# quantity-based check: values move with prices, so look at quantities (tons)
print("=== RARE EARTHS")
for g in ["re_metal", "re_cerium", "re_comp", "thorium_ores", "minerals_nec", "magnets"]:
    s = d[d.g == g]
    e = s.groupby("i").v.sum().sort_values(ascending=False)
    i = s.groupby("j").v.sum().sort_values(ascending=False)
    sh = e / e.sum()
    print(f"{g}: {s.v.sum()/1e6:.2f} bn, links {s.groupby(['i','j']).ngroups}, eff exp {1/(sh**2).sum():.1f}, top exp", ", ".join(f"{c} {v/e.sum():.0%}" for c, v in e.head(4).items()), "| top imp", ", ".join(f"{c} {v/i.sum():.0%}" for c, v in i.head(4).items()))
# China flows
for g in ["re_comp", "re_metal", "magnets"]:
    s = d[d.g == g]
    print(g, "China share of imports:", round(s[s.j == "CHN"].v.sum() / s.v.sum(), 2), "China share of exports:", round(s[s.i == "CHN"].v.sum() / s.v.sum(), 2))

print("=== POLYSILICON")
s = d[d.g == "polysi"]
i = s.groupby("j").v.sum().sort_values(ascending=False)
print("top importers:", ", ".join(f"{c} {v/i.sum():.0%}" for c, v in i.head(8).items()))
print("Spearman polysilicon imports vs wafer exports:", round(sp(imp.polysi, exp.wafers), 2), "vs solar exports:", round(sp(imp.polysi, exp.solar), 2))
print("China: polysilicon exports", round(exp.polysi.get("CHN", 0), 2), "bn, solar exports", round(exp.solar.get("CHN", 0), 1), "bn")
