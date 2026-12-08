# A Network View of Strategic Industries

Network Science HS26 final project (UZH): Stähle Joscha; Ueda Hiromichi; Wille Louise; Spinelli Mattia.

Research question: how do the structure and resilience of the global trade networks for crude oil, semiconductors and defense differ from one another, and how fragile are these networks?

## Structure
- `build_networks.ipynb`: loads BACI 2024, checks the data, builds the four network layers and writes them as GML. Run it from the repository root (or in Colab, see the path cell).
- `analysis_layers.ipynb`: part 1, each layer separately and weighted (why weighted, weighted reciprocity, strength distributions, concentration, weighted clustering and assortativity, z-scores against two null models, bow-tie structure, weighted PageRank, CheiRank and betweenness with rank comparison, robustness of the trade value). Reads only the GML files; runtime about 3 minutes.
- `robustness_focus.ipynb`: part 2, what happens to each network when exporters drop out, measured on the importers. Exporter attack with supply retained, weighted global efficiency and share of importers hit (each removed exporter marked), random failure with and without the key exporter of each layer, single-exporter removal (supply loss against connectivity loss among the other countries), supply redundancy, network-level scenarios (Taiwan, Gulf exporters, USA in defense and others), demand side (APAC importers), indirect exposure through intermediaries; appendix with rankings and the data-based selection rationale. Runtime about 2 minutes.
- `project_selection_form_draft.md`: project description as submitted in the selection form (November 2026).
- `figures/`: figures written by the analysis notebooks.
- `network_gml/`: the four layers for 2024 (directed, weighted; edge weight = trade value in thousand USD). All layers share the same 226 country nodes; countries without trade in a layer are isolated nodes.

## Layers (2024)

| Layer | HS codes | Active nodes | Edges | Value (bn USD) |
|---|---|---|---|---|
| All goods | all products | 226 | 28'909 | 22'944 |
| Oil | 270900 | 167 | 1'243 | 1'324 |
| Semiconductors | 8541, 8542 without 854142, 854143, 854160 | 226 | 9'431 | 989 |
| Defense | chapter 93, 871000, 890610 | 216 | 4'248 | 37 |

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
