# Network layers: final selection (2026-12-11)

The check-up noted that oil, semiconductors and defense are linked only indirectly. The layers are therefore chosen along the production line of each industry: inputs, the core product and, for oil, the processed product. This document gives the selected layers and the reasons for each. The full list of 51 candidates (current layers, candidates and split layers) with all figures is in `docs/layer_candidates.csv`.

**Data:** BACI HS22, release 202601 (Gaulier and Zignago 2010), values in thousand USD, shown here in bn USD for 2024. Reproduce with `python docs/layer_candidates.py baci_data docs/layer_candidates.csv` and `python docs/layer_candidates_checks.py baci_data`, both run from the repository root.

## 1. Selected layers

| Industry | Layer | Stage | HS codes | bn USD | Exporters | Links | Eff. exporters | Top-3 exporters | Change 2022–24 |
|---|---|---|---|---|---|---|---|---|---|
| Baseline | All goods | baseline | all | 22'944 | 226 | 28'909 | | | |
| Oil | Crude oil | core | 270900 | 1'324 | 136 | 1'243 | 15.0 | SAU 14%, RUS 9%, USA 9% | -14% |
| Oil | Refined petroleum products | downstream | 2710 | 884 | 215 | 9'278 | 21.5 | USA 13%, IND 7%, SGP 6% | -20% |
| Semiconductors | Polysilicon (silicon, at least 99.99%) | upstream: material | 280461 | 3.6 | 61 | 595 | 4.4 | DEU 32%, USA 30%, CHN 13% | -38% |
| Semiconductors | Wafers (doped elements for electronics) | upstream: material | 381800 | 17.8 | 88 | 1'578 | 6.3 | JPN 28%, CHN 22%, USA 10% | -18% |
| Semiconductors | Chip-making equipment | upstream: equipment | 848610, 848620, 848640, 848690 | 127.4 | 157 | 3'130 | 7.2 | JPN 23%, NLD 18%, USA 15% | +2% |
| Semiconductors | Semiconductors | core | 8541, 8542 without 854142, 854143, 854160 | 988.7 | 222 | 9'431 | 7.7 | S19 23%, CHN 19%, KOR 14% | -15% |
| Defense | Explosives, propellants, detonators | upstream: input | 3601, 3602, 3603 | 5.3 | 109 | 1'869 | 17.7 | USA 17%, CAN 8%, CZE 7% | +42% |
| Defense | Military weapons and their parts | core | 9301, 930591 | 5.4 | 82 | 1'000 | 7.8 | KOR 25%, USA 20%, POL 12% | +88% |
| Defense | Ammunition | core | 9306 | 17.4 | 112 | 2'478 | 9.4 | USA 25%, BGR 14%, POL 11% | +112% |
| Defense | Armoured vehicles and warships | core | 871000, 890610 | 7.9 | 76 | 792 | 8.2 | USA 22%, CAN 18%, KOR 17% | +61% |
| Defense | Unmanned aircraft (drones) | system, dual use | 8806 | 6.7 | 146 | 2'489 | 3.9 | CHN 49%, HKG 9%, NLD 6% | +151% |

Effective exporters = $1/HHI$ of export shares (lower is more concentrated). Taiwan appears in BACI as `S19`. In total 12 layers.

## 2. Why production lines

Overlap between two layers is measured as the weighted Jaccard similarity of their normalised link weights, $\sum \min(\hat w^A_{ij}, \hat w^B_{ij}) / \sum \max(\hat w^A_{ij}, \hat w^B_{ij})$ (own measure, not from the lecture; 0 = no shared trade relations, 1 = identical).

- **The original three layers barely overlap:** 0.02 between oil and semiconductors, 0.05 between oil and defense, 0.04 between semiconductors and defense. A multiplex of these three alone shows little coupling.
- **Neighbouring stages of one production line overlap more:**
  - crude oil and refined products: 0.10;
  - polysilicon and wafers: 0.18;
  - wafers and semiconductors: 0.20;
  - chip-making equipment and semiconductors: 0.18;
  - ammunition and military weapons: 0.23;
  - explosives and the former defense layer: 0.14.

  Layers along one production line are therefore coupled, which gives the multiplex analysis real structure to work with.
- **Concentration differs along the chain** (e.g. polysilicon 4.4 effective exporters, explosives 17.7), so robustness can be compared between stages of the same industry.

## 3. Rationale per layer

### 3.1 Oil

- **Crude oil (core):** unchanged from the current analysis.
- **Refined products:** included because refining is the step that cannot easily be replaced.
  - Direct dependency on crude: countries that import much crude also export much refined product (Spearman 0.71). The refining hubs import crude and export products: India (142 bn USD crude imports, 58 bn product exports), Korea (84 and 51), Singapore (29 and 57), the Netherlands (55 and 50).
  - Not replaceable in the short term: 96 of the 169 countries that import more than 0.1 bn USD of refined products import no crude (18% of world product imports). They have no refining of their own, and building refining capacity takes years.
  - It allows a scenario the crude layer cannot show: the loss of a refining hub such as India or Singapore.
  - Caveat: refining hubs re-export products made from imported crude, so the layer partly reflects processing location rather than resource ownership.

### 3.2 Semiconductors

- **Polysilicon:** the first material stage.
  - Concentrated (Germany 32%, USA 30%).
  - Its trade links overlap much more with wafers (0.18) than with solar cells (0.03).
  - Caveat: semiconductor-grade and solar-grade polysilicon share one code. Importers are split between solar producers (Vietnam 24%, China 24%) and chip and wafer producers (Japan 17%, Korea 7%, Taiwan 5%). China's large domestic production is barely traded (0.45 bn USD exports). The layer is small (595 links).
- **Wafers:** direct input to chip making and Japan-centred (28%).
- **Chip-making equipment:**
  - The equipment stage is subject to export controls (Netherlands, Japan, USA).
  - Importers are concentrated (5.8 effective importers).
  - Specific HS heading (8486); flat-panel equipment (848630) is excluded.
- **Semiconductors (core):** unchanged; solar cells and piezo-electric crystals stay excluded.

### 3.3 Defense

The former combined layer (chapter 93, 871000, 890610) is replaced by its military parts plus two related layers. Keeping the combined layer as well would count the same flows twice, and it contained civilian firearms.

- **Military weapons (9301, 930591):** the military part of chapter 93; grew by 88% from 2022 to 2024.
- **Ammunition (9306):** largest part of the former layer; doubled since 2022 (+112%). Caveat: includes civilian ammunition.
- **Armoured vehicles and warships (871000, 890610):** major platforms with a specific code. Caveat: few and lumpy deliveries (792 links), single contracts dominate.
- **Explosives, propellants, detonators (3601–3603):** direct input to ammunition (overlap with the former defense layer 0.14). Caveat: a large share is mining explosives.
- **Drones (8806):** the fastest-growing layer (+151%).
  - Limitation: the code mostly records consumer and commercial drones (China 49% of exports). Military drones are often not reported in customs data or are delivered as government transfers.
  - Relevance: civilian and commercial drones are increasingly used in warfare, both directly and as a source of components; the war in Ukraine is the main example (external context, not from the data). The civilian drone trade is therefore relevant to defense supply in itself.

## 4. Not selected or open

- **LNG:** not selected; it is not a substitute for crude oil.
  - Different end uses: power and heating for gas, transport and petrochemicals for crude.
  - 15 of the 19 large LNG exporters also export crude, so LNG does not diversify supply away from the same producers.
  - Crude and LNG imports moved together from 2022 to 2024 (Spearman 0.46), not in opposite directions. Caveat: these are values, which follow prices.
- **Rare earths:** open.
  - The ores have no own code.
  - Rare-earth compounds and metals (280530, 284610, 284690; 3.1 bn USD, 1'375 links) are measurable but show the mining stage: Myanmar and Laos supply China, which takes 57% of imports.
  - China's processing dominance appears in permanent magnets (850511, China 62% of exports).
  - Options: a shared upstream layer for semiconductors and defense, magnets instead, or a named limitation.
- **Not measurable in BACI:** chip design and foundry services, high-purity neon and process chemicals, fighter jets, missiles and air defence systems (no own code or not reported). These are named as limitations; SIPRI is the alternative source for major weapon systems.

## 5. Data notes

- Trade values follow prices (oil and gas fell after 2022); all layers use 2024.
- BACI reconciles exporter and importer reports; confidential flows (arms, rare materials) are under-recorded.
- The current notebooks use the former defense layer; part 1 and the robustness analysis need to be rerun on the new layers.
