# Defense trade in BACI: military-specific HS 2022 selection

Date: 11 December 2026  
Project: A Network View of Strategic Industries

> **Team decision (2026-12-15):** the seven codes below form the core layer `def_military`, extended by drones (8806). Ammunition (9306) and explosives (3601–3603) are kept together as one further layer marked as mixed use (`def_ammunition_explosives`). Reasons and figures: `docs/layer_candidates.md`, section 3.3. The text below is the original selection.

## Selection rule and data

Include only **military-specific product categories identifiable at HS6**. Exclude categories that combine military products with civilian, sporting, recreational or industrial goods. The resulting layer is labelled **military-specific goods trade**; “Defense” can remain the short label in figures.

The project uses **CEPII BACI, HS22, release V202601, year 2024**. Countries are nodes, directed edges run from exporter to importer, and edge weights sum the selected trade values in thousand USD. Retain the common country set used by the other layers, including isolated nodes. Dataset settings follow the project README. [BACI]

## Final inclusion list

| HS6 | Included goods | Inclusion basis | Source |
|---|---|---|---|
| `930110` | Military artillery, including guns, howitzers and mortars | Explicitly military heading 9301. | [WCO93] |
| `930120` | Military launchers, flame-throwers and similar projectors | Within heading 9301. | [WCO93] |
| `930190` | Other military weapons within heading 9301 | Inherits the military scope of the parent heading. | [WCO93] |
| `930591` | Parts and accessories for heading 9301 military weapons | Specifically tied to military weapons. | [WCO93] |
| `871000` | Tanks, other motorised armoured fighting vehicles and their parts | Identifies fighting vehicles, whether or not fitted with weapons. | [WCO87] |
| `890610` | Warships | Separates warships from other vessels. | [WCO89] |
| `880521` | Air-combat simulators and their parts | Separates combat-training equipment from other flying trainers. | [WCO88] |

```python
DEFENSE_CODE = [
    "930110", "930120", "930190", "930591",
    "871000", "890610", "880521",
]
```

`880521` covers simulators, not actual military aircraft. The seven codes constitute one final selection; mixed ammunition categories are excluded rather than retained in alternative versions.

## Exclusions and reasons

### Ammunition and explosive inputs

| HS6/heading | Excluded products | Reason | Source |
|---|---|---|---|
| `930690` | Other munitions, projectiles and their parts | Combines military munitions with non-military projectiles, including recreational paintballs. | [CBP] |
| `930630` | Other cartridges, parts and cartridge cases | Combines military/civilian ammunition with industrial cartridges; military cases cannot be isolated at HS6. | [Census93], [CN630] |
| `930621`, `930629` | Shotgun cartridges, associated parts and air-gun pellets | No exclusive military restriction. | [Census93] |
| `360100` | Propellant powders | Includes sporting, pyrotechnic and some blasting applications. | [WCO36], [USITC36] |
| `360200` | Other prepared explosives | Military and industrial uses are not separated. | [WCO36] |
| `360310`, `360320`, `360330`, `360340`, `360350`, `360360` | Fuses, caps, igniters and detonators | Product types are identifiable, but military use is not isolated; this also applies to percussion caps (`360330`). | [WCO36] |

The exclusion of `930690` is supported by U.S. Customs ruling **HQ H054812**, which classifies paintballs under the same six-digit parent (Customs Bulletin, 26 June 2009, pp. 26–28). [CBP]

EU codes `93069010` and `93063030` identify military subsets at **eight digits**. BACI aggregates them into six-digit categories, so those distinctions cannot be recovered by filtering BACI records. [CN690] [CN630]

### Other arms and equipment

| Codes/headings | Excluded products | Reason | Source |
|---|---|---|---|
| `930200`, `930510` | Revolvers, pistols and their parts | Military, police and civilian destinations are inseparable. | [Census93] |
| `930310`, `930320`, `930330`, `930390`, `930520` | Other firearms/devices and heading 9303 shotgun/rifle parts | No military-only restriction; includes sporting and other non-military products. | [Census93] |
| `930400`, `930599` | Other arms and residual parts/accessories | Mixed products and uses. | [Census93] |
| `930700` | Bladed arms and associated articles | Does not isolate military bayonets from other articles. | [WCO93] |
| `8802`, `8806`, `8807` | Aircraft, drones and their parts | HS6 subdivisions do not generally separate military from civilian products. | [WCO88] |
| `880510`, `880529` | Aircraft launching/arresting gear and other flying trainers | No explicit military-only restriction. | [WCO88] |
| `8526`, `9013` | Radar, navigation, remote-control and optical equipment | Broad categories include non-military products. | [WCO85], [WCO90] |

For four-digit headings, exclusion applies to their six-digit children. Selecting all of Chapter 93 would violate the adopted rule. Its heading 9301 also excludes pistols, revolvers and heading 9307 arms, so `930190` does not recover every excluded military weapon. [WCO93]

## Implementation

Filter by exact membership in `DEFENSE_CODE`, using six-digit product strings:

```python
# Assumes k was loaded as strings or integers, not floating-point text.
product_code = baci["k"].astype(str).str.zfill(6)
selected = baci.loc[product_code.isin(DEFENSE_CODE)]
```

Validate the seven codes against `product_codes_HS22_V202601.csv`. The companion `defense_hs22_selection.csv` contains one flag: **`included = 1`** for selected codes and **`included = 0`** for excluded candidates.

Rebuild the defense GML and dependent results after changing the filter. Previous network totals based on a different product selection must be recalculated; this report does not provide new empirical totals.

## Interpretation limits

- **Category specificity is not verified end use.** BACI does not certify the final buyer or purpose of each shipment.
- **Coverage is deliberately incomplete.** Excluding mixed codes also removes genuine military ammunition, aircraft, drones and components. Results represent the seven selected categories, not total defense exports or military capability.
- **Recorded trade may omit sensitive detail.** Confidential commodity/partner information can be withheld or aggregated. Consequently, an absent edge is not proof that no military relationship exists. [UNconf]

### SIPRI TIV versus BACI USD

SIPRI’s **Trend-Indicator Value (TIV)** measures the standardized volume of transfers of major conventional weapons, rather than their financial value. Schematically, $\mathrm{TIV}_{ij,t}=\sum_s n_{ij,s,t}b_sc_s$, where $n_{ij,s,t}$ is the number of units of weapon system $s$ delivered from country $i$ to country $j$ in year $t$, $b_s$ is its standardized unit value based on reference production costs and technical characteristics, and $c_s$ adjusts for condition: 1 for new equipment, 0.40 for used equipment and 0.66 for significantly refurbished used equipment. The underlying value $b_s$ is **not restricted to the interval [0,1]**, so a few complex systems can outweigh many simpler ones. Rifles and most other small arms are outside SIPRI’s coverage. [SIPRI] By contrast, BACI weights $w_{ij,t}=\sum_{p\in P}v_{ij,p,t}$ sum the reconciled monetary trade values of selected products, expressed in **thousand USD on an FOB basis**. [BACI] TIV and USD therefore measure different quantities and cannot be directly converted or added together; using BACI across the project’s layers preserves a common monetary interpretation.

## Sources

Consulted on 11 December 2026. Historical sources establish classification examples or possible uses, not current market shares.

- [BACI]: CEPII, BACI database and methodology; Gaulier and Zignago (2010), CEPII Working Paper 2010-23. Project settings were checked against the supplied README; direct retrieval of the CEPII page returned HTTP 403.
- [WCO93], [WCO87], [WCO89], [WCO88], [WCO36], [WCO85], [WCO90]: World Customs Organization, HS 2022 chapters 93, 87, 89, 88, 36, 85 and 90.
- [Census93]: U.S. Census Bureau, 2022 Schedule B, Chapter 93; national subdivisions illustrate products aggregated at HS6.
- [CBP]: U.S. Customs and Border Protection, Customs Bulletin, vol. 43, no. 26, pp. 26–28, HQ H054812: paintballs.
- [CN690], [CN630]: Czech Statistical Office, HS/CN correspondences for military-purpose munitions and cartridges.
- [USITC36]: U.S. International Trade Commission, publication 3081, printed p. 3: non-military propellant uses; historical period 1992–1996.
- [UNconf]: UN Statistics Division, IMTS 2010 Compilation Guide, section 19.F, paragraphs 19.19–19.20: confidentiality and loss of detail.
- [SIPRI]: Arms Transfers Database, Sources and methods, sections 2–3: TIV and coverage.

[BACI]: https://www.cepii.fr/CEPII/en/bdd_modele/bdd_modele_item.asp?id=37
[WCO93]: https://www.wcoomd.org/-/media/wco/public/global/pdf/topics/nomenclature/instruments-and-tools/hs-nomenclature-2022/2022/1993_2022e.pdf
[WCO87]: https://www.wcoomd.org/-/media/wco/public/global/pdf/topics/nomenclature/instruments-and-tools/hs-nomenclature-2022/2022/1787_2022e.pdf
[WCO89]: https://www.wcoomd.org/-/media/wco/public/global/pdf/topics/nomenclature/instruments-and-tools/hs-nomenclature-2022/2022/1789_2022e.pdf
[WCO88]: https://www.wcoomd.org/-/media/wco/public/global/pdf/topics/nomenclature/instruments-and-tools/hs-nomenclature-2022/2022/1788_2022e.pdf
[WCO36]: https://www.wcoomd.org/-/media/wco/public/global/pdf/topics/nomenclature/instruments-and-tools/hs-nomenclature-2022/2022/0636_2022e.pdf
[WCO85]: https://www.wcoomd.org/-/media/wco/public/global/pdf/topics/nomenclature/instruments-and-tools/hs-nomenclature-2022/2022/1685_2022e.pdf
[WCO90]: https://www.wcoomd.org/-/media/wco/public/global/pdf/topics/nomenclature/instruments-and-tools/hs-nomenclature-2022/2022/1890_2022e.pdf
[Census93]: https://www.census.gov/foreign-trade/schedules/b/2022/c93.html
[CBP]: https://www.cbp.gov/bulletins/43genno26.pdf
[CN690]: https://apl2.czso.cz/iSMS/en/cispol.jsp?ciselid=1136710&kodcis=5585
[CN630]: https://apl2.czso.cz/iSMS/en/klaspol.jsp?ciselid=1087636&kodcis=5654&kodklas=80120
[USITC36]: https://www.usitc.gov/publications/docs/pubs/industry_trade_summaries/pub3081.pdf
[UNconf]: https://millenniumindicators.un.org/wiki/spaces/I2CG/pages/6325287/F.%2BConfidential%2Bdata%2Band%2Bincomplete%2Bcoverage%2Bdue%2Bto%2Bdata%2Bomission
[SIPRI]: https://www.sipri.org/databases/armstransfers/sources-and-methods
