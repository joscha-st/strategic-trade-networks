# A Network View of Strategic Industries

Network Science HS26 final project (UZH): Stähle Joscha; Ueda Hiromichi; Wille Louise; Spinelli Mattia.

Research question: how do the structure and resilience of the global trade networks for oil, semiconductors and defense differ from one another, and how fragile are these networks? Each industry is split into layers along its production line.

## Structure
- `build_networks.ipynb`: loads BACI 2024, checks the data, builds the 10 network layers and writes them as GML together with the index `layers.csv`. Run it from the repository root (or in Colab, see the path cell); runtime under 1 minute.
- `network_gml/observed/`: the 10 layers for 2024 (directed, weighted; edge weight = trade value in thousand USD), one file `<layer>_2024.gml` per layer. All layers share the same 226 country nodes; countries without trade in a layer are isolated nodes. `layers.csv` lists every layer with industry, stage, HS codes, size and concentration.
- `docs/`: layer selection (`layer_candidates.md` with the candidate table and scripts, `defense_dataset_selection.md` with `defense_hs22_selection.csv`), null-model proposal (`null_models.md`), metrics (`metrics_talking_points.md`).
- `build_null_models.ipynb`: fits the DBCM and CReMA null models to every layer, saves 400 samples of each to `network_gml/null_models/` and checks that they keep degrees and strengths on average. Runtime under 1 minute; existing ensembles are kept unless `OVERWRITE = True`.
- `build_wb_regions.ipynb`: maps every country node to its World Bank region and writes `network_gml/regions_wb.csv`; checks coverage and counts the active countries per region in each layer. Rebuilds offline from the saved API response (`REFETCH = True` queries the API again); runtime of seconds.
- `network_gml/regions_wb.csv`: one row per node (226), columns `iso3` (key, = node id), `name`, `region_code`, `region` (World Bank, as the API returns them), `source` (`wb` or `manual`), `note` (reason for each manual row). 18 nodes the World Bank does not list (Taiwan `S19` and 17 small territories) have a region assigned by geography (`source = manual`). Four names with an encoding error in the GMLs (BLM, CIV, CUW, TUR) are corrected in the CSV only.
- `network_gml/regions_wb_raw.json`: raw response of the World Bank country API, `https://api.worldbank.org/v2/country?format=json&per_page=500`, fetched 2026-12-17.
- `analysis_global_structure.ipynb`: part A, global structure of the layers (heterogeneity, reciprocity, assortativity, directed clustering, bow-tie, Theil concentration by region, `semi_upstream` against its components). Binary metrics are tested against the DBCM; weighted metrics against both CReMA and the proportional model, and a weighted deviation is interpreted only if it is significant in the same direction against both (as in part D). Functions in `src/global_structure.py`; tables in `results/global_structure/`, figures in `figures/global_structure/`. Runtime about 3 minutes, no cache.
- `analysis_communities.ipynb`: part C, communities against the null models, with report text. Tables in `results/communities/`, figures in `figures/communities/`.
- `analysis_robustness.ipynb`: part D, exporter attack measured on the importers, comparison with two weighted null models, critical countries per production stage, redundancy, substitution and scenarios, with report text (section 11). Tables in `results/robustness/`, figures in `figures/robustness/`. Runtime under 1 minute with the committed cache (`null_samples.csv`, `scc_dbcm.csv`, `random_failure.csv` and their `.key` files), about 4 minutes without; a change in `src/robustness.py` or in the null-model files triggers the recomputation.
- `src/global_structure.py`: functions of part A: the metrics, the null-model loop, the significance table (p-values, Benjamini–Hochberg, robust flag), the figures and `validate()`, the 188 checks of the metric functions.
- `src/robustness.py`: functions of part D, including the proportional null model (same links and strengths as CReMA, importers buy in proportion to exporter size).
- `network_gml/sensitivity/`: `def_military` without drones (8806), used as a check in part D.
- `src/null_models.py`: file paths, fitting, sampling and `load_ensemble` for the null-model files.
- `archive/`: earlier work, see `archive/README.md` (planning documents, the former four-layer networks with their part 1 and robustness notebooks and figures, the first NEMtropy test).

Load a layer:

```python
import networkx as nx
g = nx.read_gml("network_gml/observed/oil_crude_2024.gml")  # DiGraph, edge attribute "weight"
```

Load the region mapping (join on the node id, which is the ISO3 code; take region names from the file, don't hard-code them):

```python
import pandas as pd
regions = pd.read_csv("network_gml/regions_wb.csv", index_col="iso3")
region_of = regions["region"].to_dict()  # e.g. nx.set_node_attributes(g, region_of, "region")
```

## Null-model ensembles

```
network_gml/
├── layers.csv
├── regions_wb.csv                              country → World Bank region
├── regions_wb_raw.json                         raw World Bank API response
├── observed/{layer}_{year}.gml
└── null_models/
    ├── fits.csv                                fit quality, seed and file per layer and model
    ├── SHA256SUMS                              checksums of all .npz files
    ├── dbcm/{layer}_{year}_dbcm_fit.npz        fitted parameters
    ├── dbcm/{layer}_{year}_dbcm_n400.npz       400 samples (links only)
    ├── crema/{layer}_{year}_crema_fit.npz
    └── crema/{layer}_{year}_crema_n400.npz     400 samples (links + values in thousand USD)
```

DBCM samples are for binary metrics, CReMA samples for weighted metrics (see `docs/null_models.md`). Weighted results are also checked against the **proportional model** (`src/robustness.py`): same links as the DBCM and same strengths on average as CReMA, but importers buy from exporters in proportion to their size, $\langle w_{ij}\rangle = a_i b_j$. It is needed because CReMA's mean link value $1/(\beta^{out}_i+\beta^{in}_j)$ makes small importers buy about the same from every supplier and concentrates the big exporters' sales on the biggest importers (all goods: 60% of China's exports go to the USA in CReMA, 13% in the data). Its samples are not stored; `proportional_sampler` draws them on the fly, with a fixed seed per layer and sample, so parts A and D use the same 400 samples. The `.npz` files are the shared ensemble: everyone uses the committed files rather than regenerating them. Check your copy with `cd network_gml/null_models && shasum -a 256 -c SHA256SUMS`.

```python
from src.null_models import load_ensemble
ens = load_ensemble("oil_crude", "crema")  # or "dbcm"
g0 = ens.to_digraph(0)                     # sample 0 as nx.DiGraph, nodes and attributes as observed
A0 = ens.matrix(0)                         # sample 0 as dense array, node order ens.nodes
ens.marginals()["s_out"]                   # out-strengths of all samples, shape (400, N)
```

```python
from src.robustness import proportional_sampler
draw = proportional_sampler("oil_crude")   # proportional model
W0 = draw(0)                               # sample 0 as dense array, node order ens.nodes; same values on every call
```

The files store only the countries with trade in the layer (`ens.nodes`, the index order of `matrix` and `marginals`). `ens.to_digraph(i)` and `ens.to_gml(i, path)` take all nodes and node attributes (iso3, code, name) from the observed GML, so a sample looks like the observed layer: same 226 countries, isolated ones included. `template=None` gives only the countries with trade, without attributes.

## Layers (2024)

Selected along the production line of each industry; reasons in `docs/layer_candidates.md`. `semi_upstream` combines the three semiconductor input layers: use it instead of them, not together with them, since stacking would count the same flows twice.

| Layer | Industry, stage | HS codes | Active nodes | Edges | Value (bn USD) |
|---|---|---|---|---|---|
| `all_goods` | baseline | all products | 226 | 28'909 | 22'944 |
| `oil_crude` | oil, core | 270900 | 167 | 1'243 | 1'324 |
| `oil_refined` | oil, downstream | 2710 | 225 | 9'278 | 884 |
| `semi_polysilicon` | semiconductors, upstream material | 280461 | 113 | 595 | 3.6 |
| `semi_wafers` | semiconductors, upstream material | 381800 | 158 | 1'578 | 17.8 |
| `semi_equipment` | semiconductors, upstream equipment | 848610, 848620, 848640, 848690 | 198 | 3'130 | 127.4 |
| `semi_chips` | semiconductors, core | 8541, 8542 without 854142, 854143, 854160 | 226 | 9'431 | 988.7 |
| `semi_upstream` | semiconductors, upstream combined (alternative to the three layers above) | 280461, 381800, 848610, 848620, 848640, 848690 | 205 | 3'410 | 148.8 |
| `def_military` | defense, core | 930110, 930120, 930190, 930591, 871000, 890610, 880521, 8806 | 205 | 3'035 | 20.1 |
| `def_ammunition_explosives` | defense, core and upstream input (mixed use) | 9306, 3601, 3602, 3603 | 211 | 3'141 | 22.8 |

Taiwan appears in BACI as "Other Asia, nes" (ISO3 `S19`).

## Data
Raw data: CEPII BACI, HS22 version, release 202601, licence Etalab 2.0. The raw CSV files (about 360 MB per year) exceed GitHub's 100 MB file limit and are therefore not in the repository. To rebuild the networks, download and unzip them into `baci_data/`:

```bash
mkdir -p baci_data && curl -L -o baci_data/baci.zip https://www.cepii.fr/DATA_DOWNLOAD/baci/data/BACI_HS22_V202601.zip && unzip baci_data/baci.zip -d baci_data && rm baci_data/baci.zip
```

The notebook needs `BACI_HS22_Y2024_V202601.csv`, `country_codes_V202601.csv` and `product_codes_HS22_V202601.csv`.

Source page: https://www.cepii.fr/CEPII/en/bdd_modele/bdd_modele_item.asp?id=37

Citation: Gaulier, G. and Zignago, S. (2010). BACI: International Trade Database at the Product-Level. The 1994-2007 Version. CEPII Working Paper, N°2010-23.

Shared notebook (Colab): https://colab.research.google.com/drive/1YGPu_AJ2ygYSS2FLCf8M-6LjgCaOn4Ax

## Environment

Managed with [uv](https://docs.astral.sh/uv/): `pyproject.toml` lists the dependencies, `uv.lock` pins exact versions.

- **Setup / after every `git pull`:** `uv sync`, then select the kernel `.venv/bin/python`.
- **Add or remove packages:** `uv add <pkg>` (`--dev` for tools like ruff), `uv remove <pkg>`. Upgrade with `uv lock --upgrade-package <pkg>`. Never `pip install` into `.venv`: it is not recorded and `uv sync` removes it.
- **Never edit `uv.lock` by hand.** Only uv writes it; commit it together with `pyproject.toml`. On a merge conflict in `uv.lock`, resolve `pyproject.toml`, then run `uv lock` to regenerate it.
- **Run commands:** `uv run <cmd>`; global CLI tools with `uv tool install <tool>`.
- **Lint and format ([ruff](https://docs.astral.sh/ruff/)):** `uv run ruff check --fix .` and `uv run ruff format .`. Commit pure reformatting separately from content changes. *Why ruff?* One fast tool for linting and formatting that also catches real bugs (unused or undefined names) and handles notebooks natively.
- **Notebook diffs ([nbdime](https://nbdime.readthedocs.io/)):** once per machine, `uv tool install nbdime && nbdime config-git --enable --global`. Then `git diff` and `git merge` work per cell; `nbdiff -s nb.ipynb` shows code changes only, `git difftool --tool=nbdime nb.ipynb` opens a side-by-side view, `git mergetool --tool=nbdime nb.ipynb` resolves conflicts. *Why nbdime?* An `.ipynb` file is JSON with outputs and metadata, so plain git diffs are unreadable and merges break the file; nbdime diffs and merges per cell.
- **Merge conflicts in notebooks:** never use GitHub's "Resolve conflicts" button on `.ipynb` files (it edits raw JSON and easily breaks the notebook). Resolve locally instead: `git fetch && git merge origin/main` on your branch, then `git mergetool --tool=nbdime <notebook>.ipynb` for each conflicted notebook, `git commit`, `git push`. To avoid conflicts: clear large outputs before committing, agree who edits which notebook, merge `main` into your branch often, and don't edit the same notebook in Colab and git in parallel.
