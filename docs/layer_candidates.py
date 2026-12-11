import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

D = Path(sys.argv[1])
OUT = Path(sys.argv[2])

# id: (industry, tier, label, include prefixes, exclude prefixes)
C = {
    # ---------------- oil
    "O0": ("Oil", "current", "Crude oil", ["270900"], []),
    "O1": ("Oil", "upstream", "Oil and gas drilling equipment (boring machinery, drill pipe, casing, platforms)", ["843041", "843049", "843143", "730422", "730423", "730424", "730429", "890520"], []),
    "O2": ("Oil", "upstream", "Pipeline line pipe", ["730411", "730419"], []),
    "O3": ("Oil", "substitute", "Natural gas: LNG", ["271111"], []),
    "O4": ("Oil", "substitute", "Natural gas: pipeline (gaseous)", ["271121"], []),
    "O5": ("Oil", "substitute", "Coal", ["270111", "270112", "270119"], []),
    "O6": ("Oil", "downstream 1", "Refined petroleum products (fuels)", ["2710"], []),
    "O7": ("Oil", "downstream 1", "LPG (propane, butanes)", ["271112", "271113"], []),
    "O8": ("Oil", "downstream 1", "Petroleum coke, bitumen, residues", ["2713"], []),
    "O9": ("Oil", "downstream 2", "Basic petrochemicals (olefins, aromatics, methanol)", ["271114", "290121", "290122", "290123", "290124", "290220", "290230", "290241", "290242", "290243", "290244", "290250", "290511"], []),
    "O10": ("Oil", "downstream 3", "Plastics in primary forms (PE, PP, PS, PVC, PET/polyesters)", ["3901", "3902", "3903", "3904", "3907"], []),
    "O11": ("Oil", "downstream 3", "Synthetic rubber", ["4002"], []),
    "O12": ("Oil", "downstream 2", "Ammonia and nitrogen fertilizers (gas-based)", ["281410", "310210", "310230"], []),
    "O13": ("Oil", "transport", "Tankers (ships)", ["890120"], []),
    # ---------------- semiconductors
    "S0": ("Semiconductors", "current", "Semiconductors (8541, 8542 without solar, piezo)", ["8541", "8542"], ["854142", "854143", "854160"]),
    "S0a": ("Semiconductors", "current, split", "Integrated circuits: processors", ["854231"], []),
    "S0b": ("Semiconductors", "current, split", "Integrated circuits: memories", ["854232"], []),
    "S0c": ("Semiconductors", "current, split", "Discrete devices (8541 without solar, piezo)", ["8541"], ["854142", "854143", "854160"]),
    "S1": ("Semiconductors", "upstream: material", "Silicon, high purity (polysilicon)", ["280461"], []),
    "S2": ("Semiconductors", "upstream: material", "Silicon, metallurgical", ["280469"], []),
    "S3": ("Semiconductors", "upstream: material", "Wafers (doped elements for electronics)", ["381800"], []),
    "S4": ("Semiconductors", "upstream: minerals", "Gallium, germanium, indium, niobium, vanadium (unwrought)", ["811292"], []),
    "S5": ("Semiconductors", "upstream: minerals", "Arsenic", ["280480"], []),
    "S6": ("Semiconductors", "upstream: minerals", "Rare earths (metals and compounds)", ["280530", "284610", "284690"], []),
    "S7": ("Semiconductors", "upstream: minerals", "Tantalum and tungsten (unwrought)", ["810320", "810194"], []),
    "S8": ("Semiconductors", "upstream: gases, chemicals", "Rare gases other than argon (neon, krypton, xenon)", ["280429"], []),
    "S9": ("Semiconductors", "upstream: gases, chemicals", "Hydrogen fluoride", ["281111"], []),
    "S10": ("Semiconductors", "upstream: gases, chemicals", "Photographic/photoresist chemical preparations", ["370790"], []),
    "S11": ("Semiconductors", "upstream: equipment", "Chip-making equipment (8486 without flat panel)", ["848610", "848620", "848640", "848690"], []),
    "S12": ("Semiconductors", "downstream 1", "Printed circuit boards", ["853400"], []),
    "S13": ("Semiconductors", "downstream 2", "Computers and parts (8471, 847330)", ["8471", "847330"], []),
    "S14": ("Semiconductors", "downstream 2", "Smartphones", ["851713"], []),
    "S15": ("Semiconductors", "downstream 2", "Telecom network equipment (base stations, routers)", ["851761", "851762"], []),
    "S16": ("Semiconductors", "downstream 2", "Flat panel display modules", ["8524"], []),
    "S17": ("Semiconductors", "related", "Solar cells and modules (currently excluded)", ["854142", "854143"], []),
    # ---------------- defense
    "D0": ("Defense", "current", "Arms (ch. 93), armoured vehicles, warships", ["93", "871000", "890610"], []),
    "D0a": ("Defense", "current, split", "Military weapons and their parts only (9301, 930591)", ["9301", "930591"], []),
    "D0b": ("Defense", "current, split", "Civilian firearms and parts (9302-9304, 930510, 930520, 930599)", ["9302", "9303", "9304", "930510", "930520", "930599"], []),
    "D0c": ("Defense", "current, split", "Ammunition (9306)", ["9306"], []),
    "D0d": ("Defense", "current, split", "Armoured vehicles and warships", ["871000", "890610"], []),
    "D1": ("Defense", "upstream: inputs", "Explosives, propellants, detonators", ["3601", "3602", "3603"], []),
    "D2": ("Defense", "upstream: inputs", "Nitrocellulose", ["391220"], []),
    "D3": ("Defense", "upstream: inputs", "Ammonium nitrate (dual use)", ["310230"], []),
    "D4": ("Defense", "upstream: materials", "Titanium (unwrought, other)", ["810820", "810890"], []),
    "D5": ("Defense", "upstream: materials", "Permanent magnets (rare-earth based)", ["850511"], []),
    "D6": ("Defense", "systems, dual use", "Unmanned aircraft (drones)", ["8806"], []),
    "D7": ("Defense", "systems, dual use", "Helicopters over 2 t", ["880212"], []),
    "D8": ("Defense", "systems, dual use", "Aircraft 2-15 t", ["880230"], []),
    "D9": ("Defense", "systems, dual use", "Aero engines and parts (turbojets, turboprops)", ["841111", "841112", "841121", "841122", "841191"], []),
    "D10": ("Defense", "systems, dual use", "Radar and radio navigation", ["852610", "852691"], []),
    "D11": ("Defense", "systems, dual use", "Weapon sights, periscopes, lasers", ["901310", "901320"], []),
    "D12": ("Defense", "systems, dual use", "Spacecraft, satellites, launch vehicles", ["880260"], []),
    "D13": ("Defense", "systems, dual use", "Nuclear: enriched uranium, plutonium, reactors, fuel", ["284420", "840110", "840130"], []),
}

countries = pd.read_csv(D / "country_codes_V202601.csv")
iso = dict(zip(countries.country_code, countries.country_iso3))
products = pd.read_csv(D / "product_codes_HS22_V202601.csv", dtype=str).code


def codes(inc, exc):
    s = {c for c in products if any(c.startswith(p) for p in inc)}
    return s - {c for c in s if any(c.startswith(p) for p in exc)}


CODES = {k: codes(v[3], v[4]) for k, v in C.items()}
ALL = set().union(*CODES.values())

frames = {}
for y in [2022, 2023, 2024]:
    df = pd.read_csv(D / f"BACI_HS22_Y{y}_V202601.csv", usecols=["i", "j", "k", "v"], dtype={"k": str})
    df["k"] = df.k.str.zfill(6)
    frames[y] = df[df.k.isin(ALL)].copy()
    if y == 2024:
        allg = df.groupby("i").v.sum()
        allg.index = allg.index.map(iso)
    print("read", y, file=sys.stderr)


def stats(k):
    rows = {}
    vals = {}
    for y, df in frames.items():
        sub = df[df.k.isin(CODES[k])]
        vals[y] = sub.v.sum() / 1e6
        if y == 2024:
            g = sub.groupby(["i", "j"]).v.sum().reset_index()
            g["i"], g["j"] = g.i.map(iso), g.j.map(iso)
            s_out = g.groupby("i").v.sum().sort_values(ascending=False)
            s_in = g.groupby("j").v.sum()
            share = s_out / s_out.sum()
            sh_in = s_in / s_in.sum()
            rows = {
                "value 2024 (bn USD)": vals[y],
                "exporters": int((s_out > 0).sum()),
                "importers": int((s_in > 0).sum()),
                "links": len(g),
                "eff. exporters (1/HHI)": 1 / (share**2).sum(),
                "eff. importers (1/HHI)": 1 / (sh_in**2).sum(),
                "top-1 share": share.iloc[0],
                "top-3 exporters": ", ".join(f"{c} {v:.0%}" for c, v in share.head(3).items()),
                "S19 (Taiwan) export share": share.get("S19", 0.0),
                "_s_out": s_out,
                "_g": g,
            }
    rows["value 2022"] = vals[2022]
    rows["value 2023"] = vals[2023]
    rows["change 2022-24"] = vals[2024] / vals[2022] - 1 if vals[2022] else np.nan
    return rows


R = {k: stats(k) for k in C}


def compare(a, b):
    # Spearman of export strengths over countries exporting in either layer; weighted Jaccard of normalised link weights
    sa, sb = R[a]["_s_out"], R[b]["_s_out"]
    idx = sa.index.union(sb.index)
    rho = spearmanr(sa.reindex(idx, fill_value=0), sb.reindex(idx, fill_value=0)).correlation
    ga = R[a]["_g"].set_index(["i", "j"]).v
    gb = R[b]["_g"].set_index(["i", "j"]).v
    ga, gb = ga / ga.sum(), gb / gb.sum()
    idx = ga.index.union(gb.index)
    ga, gb = ga.reindex(idx, fill_value=0), gb.reindex(idx, fill_value=0)
    return rho, np.minimum(ga, gb).sum() / np.maximum(ga, gb).sum()


MAIN = {"Oil": "O0", "Semiconductors": "S0", "Defense": "D0"}
out = []
for k, (ind, tier, label, inc, exc) in C.items():
    r = R[k]
    rho, jac = compare(k, MAIN[ind]) if k != MAIN[ind] else (1.0, 1.0)
    out.append({
        "id": k, "industry": ind, "tier": tier, "layer": label, "HS codes": ", ".join(inc) + (f" (without {', '.join(exc)})" if exc else ""),
        **{c: v for c, v in r.items() if not c.startswith("_")},
        "Spearman exports vs main layer": rho, "weighted Jaccard links vs main layer": jac,
    })
df = pd.DataFrame(out)
df.to_csv(OUT, index=False)

# cross-industry links between the three current layers and selected candidates
pairs = [("O0", "S0"), ("O0", "D0"), ("S0", "D0"), ("O10", "S0"), ("S6", "D5"), ("S4", "S0"), ("S11", "S0"), ("D6", "S0"), ("D1", "D0"), ("O6", "O0"), ("O3", "O0"), ("S13", "S0")]
for a, b in pairs:
    rho, jac = compare(a, b)
    print(f"{a} vs {b}: spearman {rho:.2f}, wJaccard {jac:.2f}")
pd.set_option("display.width", 250, "display.max_colwidth", 60, "display.max_rows", 100)
print(df[["id", "layer", "value 2024 (bn USD)", "exporters", "links", "eff. exporters (1/HHI)", "eff. importers (1/HHI)", "top-3 exporters", "change 2022-24", "Spearman exports vs main layer", "weighted Jaccard links vs main layer"]].round(2).to_string(index=False))
