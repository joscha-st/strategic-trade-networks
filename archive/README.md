# Archive

Earlier work, kept for reference. Not maintained; the current layers are in `network_gml/` (see the main README).

- `planning/`: planning documents up to the first check-up.
  - `planning.md`: analysis plan (metrics, null models, robustness, open questions) with status as of 2026-12-05.
  - `checkin_questions.md`: outline and questions for the check-up.
  - `project_selection_form_draft.md`: project description as submitted in the selection form (November 2026).
- `v1_four_layers/`: analysis of the former four layers (all goods, crude oil, semiconductors, defense = chapter 93, 871000, 890610).
  - `network_gml/`: the four GML files.
  - `analysis_layers.ipynb`: part 1 (weighted structure, null models N1 and N2, bow-tie, centrality, robustness of trade value).
  - `robustness_focus.ipynb`: part 2 (exporter removal measured on the importers, scenarios).
  - `figures/`: figures written by both notebooks.
- `test_nemtropy.ipynb`: first test of the NEMtropy null models (DBCM, CReMA) on crude oil 2024: solver choice, sample size, unit invariance. Its conclusions are used in `build_null_models.ipynb`. Run it from the repository root.

The two notebooks read `network_gml/` and write `figures/` relative to the repository root. To rerun them on the old layers, set `GML_DIR` to `archive/v1_four_layers/network_gml`; to use them for the new layers, copy them back to the root and update the layer names.
