# Analysis planning: trade networks of strategic industries

Scope: the trade networks of the oil, semiconductor and defense industries, compared with each other and with a baseline (all trade). First step: the **oil network, 2024**, used to agree on the analysis framework.

## Status (2026-12-05)

**Built** (`build_networks.ipynb`): all four layers on a common set of 226 country nodes. Oil `270900`; semiconductors `8541`, `8542` without solar cells and LEDs (`854142`, `854143`, `854160`); defense chapter 93, `871000`, `890610`; all goods. Some facts further down (e.g. `DEFENSE_CODE = []`, "baseline not built yet") predate this.

**Done, all weighted** (`analysis_layers.ipynb`, `robustness_focus.ipynb`):
- A: strength distributions, weighted reciprocity, Barrat weighted clustering, strength assortativity and weighted $k_{nn}$; z-scores against two null models (values reshuffled; directed edge swap + values reshuffled); bow-tie with value shares (all links and links of at least 1 m USD).
- B: export and import HHI, $N^{\mathrm{eff}}$, weighted PageRank, CheiRank and betweenness ($d = 1/w$), Spearman and Kendall against strength, rank-disagreement table.
- D: random vs targeted removal on trade value; exporter attack with supply retained $S$ (= $\Psi$), weighted global efficiency and share of importers losing more than half of their supply; random failure with and without the key exporter; single-exporter removal; scenarios (Taiwan, Gulf exporters, USA in defense, others); demand side; indirect exposure through intermediaries (semiconductors).
- Not done yet: C (communities), E (multiplex), strength-preserving null models (CReMA), binary SCC attack curve, GDP / distance data, SIPRI.

**Five findings from the figures**

![Distributions](figures/p1_distributions.png)
Link values span more than ten orders of magnitude and strengths are heavy-tailed in every layer, and the largest 1% of links carry 35% (oil) to 88% (semiconductors) of the value, which is why all measures are weighted.

![Null models](figures/p1_null_models.png)
Against both null models, large flows cluster and connect large traders in every layer (clustering and strength assortativity above the null), reciprocity is far above the null except in oil (one-way flows), and importers spread their purchases more evenly than random placement would.

![Exporter attack](figures/p2_attack_sequence.png)
Removing the three largest exporters leaves semiconductor importers with 46% of their supply, against 98.5% after three random removals, and the efficiency falls fastest where the removed exporter is also a connector (USA in defense: 52% after one removal).

![Single-exporter removal](figures/p2_single_removal.png)
The largest suppliers Taiwan and Saudi Arabia cut supply but hardly connectivity, while one hub per layer holds the others together (USA in oil 38% and defense 47%, China in all goods 27% and semiconductors 16%).

![Supplier diversity](figures/p2_supplier_diversity.png)
Relevant importers of oil and arms have a median of 3.6 effective suppliers against 11.6 for all goods, so the strategic layers have far less redundancy.

---

# Data

**Sources**
- Trade: BACI (CEPII), HS22, version 202601, year 2024. Products are selected by HS code. Values are in **thousand USD**.
- Bilateral distance: CEPII GeoDist (`dist`, `distcap`, `distw`, in km), keyed by ISO3.
- GDP: World Bank WDI, `NY.GDP.MKTP.CD` (current USD), for the GDP / gravity null models.
- Others, if an industry needs them (e.g. SIPRI arms transfers for defense; discussed, not yet adopted).

**Network structure** (built in `build_networks.ipynb`)
- Node attributes: `{'iso3': 'NLD', 'code': 528, 'name': 'Netherlands'}`.
- A directed edge $i \to j$ means that $i$ exports to $j$.
- Edge weight $w_{ij}$ = trade value in k USD.

**Oil network, 2024 (HS 270900, crude petroleum)**

| Quantity | Value | Quantity | Value |
|---|---|---|---|
| $N$ (countries) | 167 | $L$ (edges) | 1243 |
| density $L/(N(N-1))$ | 0.0448 | self-loops | 0 |
| $W=\sum_{ij} w_{ij}$ | $1.32\times10^{9}$ k USD | weight range | $10^{-3}$ to $1.0\times10^{8}$ k USD |
| largest SCC | 107 nodes | weakly connected components | 1 |
| pure exporters ($k^{\mathrm{in}}=0$) | 25 | pure importers ($k^{\mathrm{out}}=0$) | 31 |
| binary reciprocity | 0.237 | median weight | $4.5\times10^{4}$ k USD |

## Defense: SIPRI Arms Transfers Database

Discussed as the defense data source; not yet adopted. Source: [SIPRI Arms Transfers Database](https://www.sipri.org/databases/armstransfers). Quotes below are from its [sources and methods](https://www.sipri.org/databases/armstransfers/sources-and-methods) page unless marked otherwise.

**What the data are**
- **Unit: trend-indicator value (TIV), not USD.** TIV is "intended to represent the transfer of military resources rather than the financial value of the transfer". TIV figures "should therefore *not* be directly compared with gross domestic product (GDP), military expenditure, sales values". [Lebacher, Thurner & Kauermann (2019)](https://doi.org/10.1177/1471082x18817673) describe TIV as "based on production costs".
- **Coverage: major conventional weapons only.** "SIPRI covers only what it terms major weapons." The database "does not cover other military equipment such as small arms and light weapons (SALW)". Also excluded: "Trucks, artillery under 100-mm calibre, ammunition, support equipment and components", and repair and support services and technology transfers.
- **Time: by year of delivery.** The field "Year(s) of deliveries" is recorded, and TIV is computed from "the number of weapon systems or subsystems delivered in a given year". The page does not say explicitly how an order delivered over several years is split across years.
- **Completeness:** [Åkerman & Larsson Seim (2014)](https://doi.org/10.1016/j.jce.2014.03.001) report SIPRI's assurance that "the arms trade not captured by the dataset is negligible".
- **Versions:** SIPRI updates once a year (last update 9 March 2026, covering 1950–2025), and each update replaces all earlier data.
- **Access:** no official API or bulk download was found; data are exported from the web form. Free download and analytical use are allowed under SIPRI's [fair-use terms](https://www.sipri.org/databases/terms); commercial use needs a licence.

**How to build the network** (following [Åkerman & Larsson Seim (2014)](https://doi.org/10.1016/j.jce.2014.03.001), who analyse the arms trade network year by year)
1. **Year and edges.** Use **2024**, the same year as the BACI oil network. An edge $i\to j$ is the total TIV delivered by $i$ to $j$ in 2024, summed over all weapon categories. Delivery year matches what BACI records: goods that actually moved. Export from the TIV tables (supplier × recipient by year) if they give this; the trade register lists orders and may not split multi-year deliveries by year.
2. **Nodes.**
   - Remove rebel groups and other non-state recipients, as Åkerman & Larsson Seim do: "we eliminate rebel groups from the sample".
   - Decide what to do with organisations listed as recipients (e.g. NATO, UN, African Union). Dropping them is simplest.
   - Map SIPRI country names to ISO3, so nodes carry the same `{iso3, code, name}` attributes as the BACI networks. This likely needs a hand-made lookup table.
   - Check for isolates and small components. Åkerman & Larsson Seim dropped the only isolated pair and reported the loss ("22 out of 14,343 observations"); do the same.
3. **Weights.** TIV is not USD, so compare the defense network with the others only through each network's own null model (z-scores) or rankings, never raw values. For weighted null models, prefer CReMA, which handles continuous weights. A single year will be sparse, so check $N$, $L$ and density before choosing binary measures such as clustering and assortativity.
4. **Reproducibility.** Save the raw export with the database version and the exact filters used.
5. **Optional cross-check against customs data.** Åkerman & Larsson Seim compare arms trade with aggregate Comtrade trade. Similarly, build a BACI network from HS 93 for 2024 and measure its edge overlap with the SIPRI network. This shows how well customs data capture the defense trade.

**Open questions**
- Do we adopt SIPRI, or BACI HS 93, or both (with the cross-check)?
- Does the TIV-table export give supplier × recipient values for a single year, and how does it handle multi-year deliveries?
- Which organisations and non-state recipients do we drop?

## Open questions

- **Which HS codes for each industry?** Settle by literature review.
  - Oil: currently `270900` (crude only). Should refined products (`2710`) or natural gas (`2711`) be included?
  - Semiconductors: currently `8541`, `8542`. Which value-chain stage? Discrete devices (8541), integrated circuits (8542) and manufacturing equipment (8486) behave very differently.
  - Defense: no codes yet. How well HS 93 captures the arms trade is untested; see [Defense: SIPRI](#defense-sipri-arms-transfers-database) for the alternative source and a cross-check.
- **Tiny flows.** The smallest weight is USD 1. Should binary measures (bow-tie, reciprocity, assortativity, clustering) use a threshold, e.g. USD 1 million, or a percentile of the weight distribution?
- **Baseline network.** The all-trade network is not built yet. It is nearly complete, so many binary measures are trivial on it. Compare networks through z-scores against each network's own null model, not raw values.
- **Re-export hubs.** BACI records contracts, not physical routes. Countries like the Netherlands (Rotterdam) and Singapore may look central because of re-exports.
- **Domestic production is missing.** A large producer's imports say little about its dependency. Do we add crude production data?
- **GDP gaps.** 9 of the 167 nodes have no 2024 GDP in WDI: AIA, COK, CUB, GIB, GRL, S19 ("Other Asia, nes"), SHN, SSD, VGB. Drop them, impute them, or use another source (e.g. IMF WEO)?
- **Units.** BACI is in k USD and GDP is in USD; convert once, at load time. Null models with integer weights (WRG, DWCM, DECM) depend on the unit.

**Answers so far (2026-12-05)**
- HS codes: crude only (`270900`); semiconductors `8541`, `8542` without solar cells and LEDs (`854142`, `854143`, `854160`); defense chapter 93, `871000` (tanks), `890610` (warships). Chapter 93 includes civilian firearms (stated as a limitation).
- Tiny flows: no threshold; all measures are weighted, so tiny flows carry almost no weight. Thresholds only where a measure is binary: bow-tie repeated with links of at least 1 m USD; "relevant" importers and exporters (at least 0.1% of the layer) for counts of affected countries.
- Baseline: built (all goods, 226 nodes, 28'909 edges). All layers share the same 226 country nodes; countries without trade in a layer are isolates.
- Re-export hubs: handled through the indirect exposure measure (D) for semiconductors; connectivity loss shows that transit hubs matter little (Netherlands in oil 3%).

**Worth doing**
- Time check: rebuild the layers for 2022 and 2023 (same BACI release) and test whether the key results (key exporters, supply loss, redundancy) are stable.
- Sensitivity of the thresholds: 0.1% for relevant importers (try 0.05% and 0.5%), 1 m USD for the bow-tie.

- **Decision deadline:** Either run a single 2024 SIPRI vs. BACI Ch. 93 edge-overlap cross-check, or formally drop SIPRI and keep BACI Ch. 93 (+ `871000`, `890610`) with the civilian-firearms limitation clearly stated.

---

# Analysis

All rows are for one network (oil, 2024). Null-model short names are defined in [Null models](#null-models).

## A. Global structure

What does the network look like as a whole? How heterogeneous are the countries, does trade flow both ways, do big traders trade with big or small ones, do partners of partners trade, and which countries are sources, core and sinks?

| Question | Metric | Null model | Interpretation |
|---|---|---|---|
| Is trade concentrated in a few countries? Is the network ER-like or scale-free? | in/out degree and strength distributions (log-binned); power-law fit compared with alternatives | ER (Poisson degrees) | A heavy tail means a few countries dominate trade. With $N=167$, claim "heavy-tailed", not "scale-free". |
| Do countries trade oil in both directions? | binary reciprocity; weighted reciprocity $r$ and $\rho_{\mathrm{NM}}$ | SWAP or DBCM (binary); WRG or DWCM (weighted, analytic) | $\rho>0$: more two-way trade than the null predicts. $\rho<0$: one-way trade from producers to consumers. |
| Do big traders trade with big or with small partners? | directed degree assortativity (4 variants); $k_{nn}$; strength version | SWAP, DBCM; CReMA for strength | $r$ below the null: hub-and-spoke (large exporters serve many small importers). $r$ close to the null: explained by the degree sequence. |
| Do partners of partners trade with each other? | directed weighted clustering | SWAP, DBCM, CReMA | Clustering above the null: regional groups with closed triangles that degrees and strengths do not explain. |
| Which countries are sources, core or sinks? | bow-tie region sizes; share of $W$ on edges between regions | SWAP, CReMA | A large IN region means many pure suppliers. The core's share of $W$ shows how much oil circulates among countries that both import and export. |
| *(added)* Is a weighted analysis needed at all? | value share of the top 1% and 10% of links; binary $\langle C\rangle$ and $r$ against the double-edge swap; binary degree attack vs value attack | SWAP (undirected, course) | Binary measures close to the null and a robust binary giant component, while 1–3 removals halve the trade value: the binary view misses structure and fragility. |
| *(added)* Do large flows connect large traders? | strength assortativity $r_s$ (log strengths, each link weighted by its value); weighted $s^w_{nn}$ | N1, N2 with observed strengths as fixed node labels | $r_s$ above the null: large flows link large traders. |

**Worth doing**: strength-preserving null (CReMA, needs Python 3.10 or newer); directed degree assortativity variants only as a binary side note.

**Binary vs. weighted contrast (oil, 2024):** On the unweighted oil graph, degree assortativity is strongly negative ($r = -0.254$ vs. $-0.086$ in the configuration model), suggesting a hub-and-spoke structure. Once weighted by trade value, strength assortativity turns positive above the null (large flows link large traders), confirming that ignoring link weights reverses the structural conclusion.

### Open questions
- What are the weighted, directed versions of the course concepts? One option: threshold the weights (from the distribution) and work on the binary or undirected graph. Which threshold?
- Which assortativity variant (out–in, in–out, …) answers the trade question, and should it use degree or strength?
- How do we compare a power law with alternatives (e.g. lognormal) when $N=167$?
- Which null model for each row? This depends on the global null-model decision.

## B. Node importance

Which countries matter, and why? Separate size (strength, degree) from position (betweenness, PageRank) and from exposure (import dependency). Check where the rankings disagree.

| Question | Metric | Null model | Interpretation |
|---|---|---|---|
| Who are the largest exporters and importers? Do they trade with many partners or a few? | in/out strength and degree; Opsahl blend for $\alpha\in\lbrace 0,0.5,1\rbrace$ | descriptive; GRAV or FIT for "larger than economic size predicts" | High rank at $\alpha=1$ but low at $\alpha=0$: volume concentrated on a few partners. |
| Which countries are intermediaries? | weighted directed betweenness with $d_{ij}=w_{ij}^{-\alpha}$ | SWAP, CReMA | Betweenness above the null is brokerage that degrees and strengths do not explain. Read it as re-export, not transit geography. |
| Which importers and exporters matter, taking their partners' importance into account? | PageRank (importers), CheiRank (exporters); Spearman/Kendall against strength; rank-disagreement table | SWAP, CReMA | High rank correlation with strength: PageRank adds nothing. Disagreements: countries that matter because of whom they trade with. |
| How dependent is each importer on a single supplier? | $Y_2^{\mathrm{in}}$ (HHI), $N^{\mathrm{eff}}$, $\pi^{\max}$; export-side $Y_2^{\mathrm{out}}$ | CReMA or DECM (most informative), DWCM | $Y_2$ above the null: more concentration than partner count and volume imply, i.e. strategic dependency. Covers imports only, not consumption. |

**Worth doing**: 
- per-node comparison of betweenness with the N2 ensemble (Week 3 style), to see which connectors are significant; Opsahl blend for $\alpha \in \lbrace 0, 0.5, 1\rbrace$ (cheap).
- Binary vs. weighted brokerage contrast (oil, 2024): Unweighted betweenness elevates transit/re-export hubs (ZAF, SGP, FRA, CHN, ITA, BEL, ESP) into the top 10 despite mid-tier export volumes, while pure extractors sit at zero betweenness. Weighted single-exporter removal shows these transit hubs barely affect global connectivity (e.g. NLD = 3% vs. USA = 38%), showing why unweighted betweenness overstates minor links.

### Open questions
- Are there other measures that make sense (e.g. the core / broker roles from the Week 3 notebook)?
- Is centrality simply a result of strength or degree? Which null model shows that best?
- Which tuning parameters: Opsahl $\alpha$, PageRank damping (0.85 by default)?
- GDP is a poor size proxy for oil exporters. Does GRAV or FIT make sense on the exporter side?

## C. Communities

Do countries form trading blocs, and do the blocs follow geography or the structure of all trade?

| Question | Metric | Null model | Interpretation |
|---|---|---|---|
| Are there trading blocs? | Louvain on directed weighted modularity $Q_d$; many seeds; scan resolution $\gamma$ | SWAP (course style), CReMA | $Q_d$ well above the null ensemble (e.g. $z>2$): blocs exist beyond what degrees and strengths explain. Neither $Q_d$ nor the number of communities means anything on its own. |
| Are the blocs geographic? | NMI between the partition and region labels | NMI of null-model partitions against the same labels | High NMI, above the null: geography drives the blocs. |
| Are oil blocs the same as all-trade blocs? | NMI between the oil and baseline partitions | NMI of null-model partitions | Low NMI: oil-specific relationships that general trade does not show. |
| Is the partition stable? | NMI across seeds; rerun with $\log(1+w)$ weights; directed vs undirected Louvain | – | Low stability: a few huge flows drive the blocs, or there is no clear bloc structure. |
| Do different algorithms agree on the blocs? | Compare Louvain against Label Propagation (Week 5 workflow); NMI between algorithms | – | High NMI confirms the blocs are not an artefact of modularity maximisation (and guards against the modularity resolution limit). |

**Implementation note:** Filter out isolate nodes (countries with zero trade in a given layer) before counting communities and computing NMI, so shared isolates across the 226-node layers do not artificially inflate NMI. Lock in World Bank regions (plus OPEC/alliances if needed) as the geographic baseline.

### Open questions
- Which predefined labels: continents, World Bank regions, OPEC membership, trade agreements?
- What is the null model in our case?
- Which resolution $\gamma$, and how many seeds?


## D. Robustness

How much of the network and of the oil volume survives if countries drop out, and which countries make importers vulnerable?

| Question | Metric | Null model | Interpretation |
|---|---|---|---|
| How fragile is connectivity? | largest SCC (and WCC) against the fraction removed $g$; random vs targeted (degree, strength, betweenness, PageRank), initial vs recalculated rankings; one critical fraction per network | ER, SWAP | Collapse much faster under targeted removal than random: connectivity depends on hubs. |
| How much volume is still delivered? | $\Phi(g)$, $\Psi(g)$ for the same removal orders | SWAP + weight shuffle, CReMA | A steep early drop means volume is concentrated in a few exporters. Against the null: is it more concentrated than strengths alone imply? |
| Which countries make importers vulnerable? | Shahnazi instability × effective share; retained supply of each importer | TBD | Countries with a high score are those whose loss hurts importers the most. |
| Do shocks propagate? | cascade model (adapted from course) | TBD | Stretch goal. Shows how far damage spreads beyond direct trading partners. |
| *(added)* How well do the remaining countries stay connected through large flows? | weighted global efficiency $E$ (Latora & Marchiori 2001), link length $w_{\max}/w_{ij}$, normalised by the intact $n(n-1)$ | random failure | $E$ falls more than $\Psi$: the removed exporter was also a connector. |
| *(added)* How many importers are badly hit? | share of relevant importers (at least 0.1% of the layer) losing more than 50% of their supply | random failure | Network-level count of severe dependency, complementing the value-weighted $\Psi$. |
| *(added)* Does one key exporter cause a lasting loss? | random failure with and without the key exporter (largest value-weighted supply loss for all others) | – | A gap that persists at every level of further failure. |
| *(added)* Which exporters are suppliers, which are connectors? | single-exporter removal: supply loss $1-\Psi$ against connectivity loss among the others $\Delta E_{others}$ | – | Above the diagonal: connector; below: pure source. |
| *(added)* What do concrete scenarios cost, compared with all goods? | $\Psi$, $E$, importers hit, value-weighted $N^{\mathrm{eff}}$ before and after, for countries and groups (Gulf exporters, Taiwan, East Asia, USA in defense, ...) | same removal in the all-goods layer | Ratio of supply lost, strategic layer against all goods. |
| *(added)* What if buyers drop out? | export loss and share of relevant exporters selling more than 50% to the group (China, APAC importers, USA) | – | Demand-side fragility. |
| *(added)* How far does a loss reach through intermediaries? | indirect exposure $e_j$ (see Metrics), semiconductors only | – | Own assumption: proportional pass-through. |

**Worth doing**:
- Binary SCC curve for the Week 7 link (one figure, as contrast to the weighted outcomes).
- Simple substitution model: importers replace lost supply from their remaining suppliers in proportion to their current shares, capped by those suppliers' exports. Gives an upper bound next to the first-order (no rerouting) lower bound.
- Demand side as a full attack (largest importers first), mirroring the exporter attack.

**Out of scope / deferred (to avoid over-scoping):**
- **Shahnazi (2023) local efficiency × instability:** Unresolved formula ambiguities in the paper; $N^{\mathrm{eff}}$, $\Psi$, and weighted global efficiency $E$ already cover importer vulnerability more cleanly.
- **Full threshold cascade models:** Indirect exposure ($e_j$) already captures second-order shock propagation in semiconductors.

### Open questions
- Can we model cascades? Which model fits trade?
- Are there other measures worth considering?
- How do we define a "giant component" for a weighted, directed network: SCC, WCC, or volume-based ($\Phi$, $\Psi$)?
- $\Phi$ and $\Psi$ are first-order damage: no rerouting, so buyers of a removed exporter do not find new suppliers. Is that acceptable?

## E. Synthesis / multiplex

*Deferred until after the core single-layer analyses (A–D) are finalized.*

---

# Metrics & models

Labels: **[course]** = covered in the course (Week 2–7 TA notebooks or lectures); otherwise a reference, or *reference TBD*.

**Notation**

$$
k^{\mathrm{out}}_i=\#\lbrace j: w_{ij}>0\rbrace,\quad k^{\mathrm{in}}_i=\#\lbrace j: w_{ji}>0\rbrace,\quad s^{\mathrm{out}}_i=\sum_j w_{ij},\quad s^{\mathrm{in}}_i=\sum_j w_{ji},\quad W=\sum_{ij}w_{ij}.
$$

**Significance test** [course]: draw an ensemble from the null model (e.g. 100–1000 samples) and report

$$
z=\frac{X_{\mathrm{obs}}-\langle X\rangle_{\mathrm{NM}}}{\sigma_{X,\mathrm{NM}}}
$$

or the empirical percentile. A quantity that a null model holds fixed cannot be tested against that model.

## Metrics

### A. Global structure

- **Degree / strength distribution** [course, Weeks 2 and 6]: log-binned $p(k)$, $p(s)$; power-law fit $p(k)\propto k^{-\gamma}$. Comparing it with alternatives (e.g. lognormal)
- **Binary reciprocity** (`nx.reciprocity`): $r_b=L^{\leftrightarrow}/L$, the share of edges whose reverse edge exists.
- **Weighted reciprocity**: [Squartini, Picciolo, Ruzzenenti & Garlaschelli (2013)](https://doi.org/10.1038/srep02729)

$$
w^{\leftrightarrow}_{ij}=\min(w_{ij},w_{ji}),\qquad r=\frac{\sum_{i\neq j}w^{\leftrightarrow}_{ij}}{W},\qquad \rho_{\mathrm{NM}}=\frac{r-\langle r\rangle_{\mathrm{NM}}}{1-\langle r\rangle_{\mathrm{NM}}}.
$$

  Node level: $s^{\leftrightarrow}_i=\sum_{j\neq i}w^{\leftrightarrow}_{ij}$, non-reciprocated out-strength $s^{\rightarrow}_i=s^{\mathrm{out}}_i-s^{\leftrightarrow}_i$, non-reciprocated in-strength $s^{\leftarrow}_i=s^{\mathrm{in}}_i-s^{\leftrightarrow}_i$. Under DWCM, $\langle r\rangle$ has a closed form (Eq. 53 of the paper):

$$
\langle r\rangle_{\mathrm{DWCM}}=\frac{\sum_{i\neq j}\frac{p_{ij}p_{ji}}{1-p_{ij}p_{ji}}}{\sum_{i\neq j}\frac{p_{ij}}{1-p_{ij}}},\qquad p_{ij}=x_iy_j.
$$

- **Assortativity** [course: undirected, unweighted]: the Pearson correlation of degrees at the two ends of an edge. Directed variants, *reference TBD*: for $\alpha,\beta\in\lbrace\mathrm{in},\mathrm{out}\rbrace$, with means and standard deviations taken over edges,

$$
r_{\alpha\beta}=\frac{\sum_{i\to j}\bigl(k^{\alpha}_i-\bar k^{\alpha}\bigr)\bigl(k^{\beta}_j-\bar k^{\beta}\bigr)}{L\,\sigma_{\alpha}\sigma_{\beta}}.
$$

  Average nearest-neighbour degree [course, Week 2]: $k_{nn}(i)=\frac{1}{k_i}\sum_j a_{ij}k_j$. Strength-based (weighted) versions: *reference TBD*.
- **Clustering** [course: undirected, unweighted]: $C_i=\dfrac{2T_i}{k_i(k_i-1)}$, where $T_i$ is the number of triangles through $i$. Directed weighted version (what `nx.clustering(G, weight="weight")` computes for directed graphs), *reference TBD*: with $\hat w_{ij}=w_{ij}/\max w$, $k^{\mathrm{tot}}_i=k^{\mathrm{in}}_i+k^{\mathrm{out}}_i$ and $k^{\leftrightarrow}_i$ the number of reciprocated pairs,

$$
C_i=\frac{\bigl[(\hat W^{[1/3]}+(\hat W^{T})^{[1/3]})^{3}\bigr]_{ii}}{2\bigl[k^{\mathrm{tot}}_i(k^{\mathrm{tot}}_i-1)-2k^{\leftrightarrow}_i\bigr]},
$$

  where $\hat W^{[1/3]}$ is the elementwise cube root.
- **Bow-tie decomposition**: [Broder et al. (2000)](https://doi.org/10.1016/S1389-1286(00)00083-9); economic-network example: [Vitali, Glattfelder & Battiston (2011)](https://doi.org/10.1371/journal.pone.0025995).
  - SCC = the largest strongly connected component;
  - IN = nodes that reach the SCC but are not reached from it;
  - OUT = nodes reached from the SCC that do not reach it;
  - TENDRILS / TUBES = nodes attached to IN or OUT that bypass the SCC;
  - DISC = the rest (empty here, since the graph is weakly connected).

  Weighted extension (our addition): the volume share between regions, e.g. $W(\mathrm{IN}\to\mathrm{SCC})/W$.

### B. Node importance

- **Degree–strength blend**: [Opsahl, Agneessens & Skvoretz (2010)](https://doi.org/10.1016/j.socnet.2010.03.006)

$$
C^{w\alpha}_{\mathrm{out}}(i)=(k^{\mathrm{out}}_i)^{1-\alpha}(s^{\mathrm{out}}_i)^{\alpha},\qquad C^{w\alpha}_{\mathrm{in}}(i)=(k^{\mathrm{in}}_i)^{1-\alpha}(s^{\mathrm{in}}_i)^{\alpha}.
$$

  $\alpha=0$ gives degree and $\alpha=1$ gives strength. Rescaling the weights does not change the rankings.
- **Betweenness** [course: unweighted]. Weighted, directed version: [Opsahl et al. (2010)](https://doi.org/10.1016/j.socnet.2010.03.006), [Brandes (2001)](https://doi.org/10.1080/0022250X.2001.9990249)

$$
d^{w\alpha}(i,j)=\min_{\text{paths } i\to j}\sum_{(u,v)\in\text{path}}\frac{1}{w_{uv}^{\alpha}},\qquad C_B(v)=\sum_{s\neq v\neq t}\frac{\sigma_{st}(v)}{\sigma_{st}}.
$$

  In NetworkX, pass $d=w^{-\alpha}$ as the weight. Passing $w$ directly would make the largest flows the longest edges.
- **PageRank / CheiRank** [course: PageRank]. Use for importers and exporters on trade data: [Ermann & Shepelyansky (2011)](https://doi.org/10.12693/APhysPolA.120.A-158). Importer score, with damping $\alpha$:

$$
\mathrm{PR}_j=\frac{1-\alpha}{N}+\alpha\Bigl[\sum_{i:\,k^{\mathrm{out}}_i>0}\mathrm{PR}_i\frac{w_{ij}}{s^{\mathrm{out}}_i}+\sum_{i:\,k^{\mathrm{out}}_i=0}\frac{\mathrm{PR}_i}{N}\Bigr].
$$

  The exporter score (CheiRank) is the same computation on the reversed graph.
- **Rank comparison** [course, Week 3]: Spearman and Kendall correlations between centralities; a rank-disagreement table.
- **Import dependency (disparity / HHI)**: [Barthélemy, Barrat, Pastor-Satorras & Vespignani (2005)](https://doi.org/10.1016/j.physa.2004.08.047)

$$
\pi_{ij}=\frac{w_{ij}}{s^{\mathrm{in}}_j},\qquad Y_2^{\mathrm{in}}(j)=\sum_i\pi_{ij}^2\in\Bigl[\frac{1}{k^{\mathrm{in}}_j},1\Bigr],\qquad N^{\mathrm{eff}}_j=\frac{1}{Y_2^{\mathrm{in}}(j)},\qquad \pi^{\max}_j=\max_i\pi_{ij}.
$$

### C. Communities

- **Louvain** [course: undirected]. Directed weighted modularity: [Leicht & Newman (2008)](https://doi.org/10.1103/PhysRevLett.100.118703); directed Louvain gain: [Dugué & Perez (2022)](https://doi.org/10.1016/j.physa.2022.127798)

$$
Q_d=\frac{1}{W}\sum_{i,j}\Bigl[w_{ij}-\gamma\frac{s^{\mathrm{out}}_i s^{\mathrm{in}}_j}{W}\Bigr]\delta(c_i,c_j)=\sum_c\Bigl[\frac{W_c}{W}-\gamma\frac{s^{\mathrm{out}}_c s^{\mathrm{in}}_c}{W^2}\Bigr].
$$

  $W_c$ is the volume traded inside community $c$.
- **NMI** [course]: for partitions $X$ and $Y$,

$$
\mathrm{NMI}(X,Y)=\frac{2\,I(X;Y)}{H(X)+H(Y)}.
$$

### D. Robustness

- **Node removal** [course, Week 7]: relative size of the largest component $S(g)$ against the fraction removed $g$; random vs targeted attack (static or recalculated rankings); critical fraction $g_c$. The weighted, directed version uses SCC or WCC (see the open questions).
- **Delivered volume** (our definitions); closest published measure: [Dall'Asta, Barrat, Barthélemy & Vespignani (2006)](https://doi.org/10.1088/1742-5468/2006/04/P04006). For a removed set $R$:

$$
\Phi(R)=\frac{\sum_{i\notin R}\sum_{j\notin R}w_{ij}}{W},\qquad \Psi(R)=\frac{\sum_{j\notin R}\sum_{i\notin R}w_{ij}}{\sum_{j\notin R}s^{\mathrm{in}}_j},\qquad \text{retained supply of } j=1-\sum_{i\in R}\pi_{ij}.
$$

- **Instability × effective share**: [Shahnazi (2023)](https://doi.org/10.1016/j.egyr.2023.08.065). The effective share is defined below, as given in the paper's table; the instability term is *TBD from the paper*.
  - **Local efficiency** (the paper attributes it to Latora & Marchiori 2001). As printed:

$$
LE_i=\frac{1}{2N}\sum_{i\in N}\frac{\sum_{j,h\in N,\,j\neq i}(a_{ij}+a_{ji})(a_{ih}+a_{hi})\Bigl(\bigl[\vec d_{jh}(N_i)\bigr]^{-1}+\bigl[\vec d_{hj}(N_i)\bigr]^{-1}\Bigr)}{\bigl(k^{\mathrm{in}}_i+k^{\mathrm{out}}_i\bigr)\bigl(k^{\mathrm{in}}_i+k^{\mathrm{out}}_i-1\bigr)-2\sum_{j\in N}a_{ij}a_{ji}}
$$

  - **Symbols, as the paper defines them:** $N$ = number of nodes; $a_{ij}$ = adjacency-matrix entry; $N_i$ = "number of neighboring nodes of node $i$"; $k^{\mathrm{in}}_i$, $k^{\mathrm{out}}_i$ = in- and out-degree; $\vec d_{jh}$ = distance between nodes $j$ and $h$.
  - **Import-side effective share** ("contribution of this study"): $LE_i\cdot\dfrac{M_i}{M}$, where $M_i$ is the imports of country $i$ and $M$ the total imports in the crude-oil import network.
  - **Export-side effective share** ("contribution of this study"): $LE_i\cdot\dfrac{X_i}{X}$, where $X_i$ is the exports of country $i$ and $X$ the total exports in the crude-oil export network.
  - **Our notation:** $M_i=s^{\mathrm{in}}_i$, $X_i=s^{\mathrm{out}}_i$, $M=X=W$, if imports and exports are measured in the same network.
  - **Issues to settle before implementing:**
    - As printed, the right-hand side sums over $i$ and divides by $N$, so it is a network average, not a node-level quantity. For a node-level $LE_i$, the likely reading is to drop $\frac{1}{N}\sum_{i}$ and keep the factor $\frac12$. Check against the paper's text.
    - $\vec d_{jh}(N_i)$ presumably means the shortest $j\to h$ distance within the subgraph of $i$'s neighbours, with $N_i$ the neighbour *set*, not its size.
    - Latora & Marchiori define local efficiency for undirected graphs; the source of this directed form is *reference TBD*. `nx.local_efficiency` is undirected only, so this has to be implemented by hand.
    - Is it binary ($a_{ij}$) or weighted (does $d$ use $1/w$)? Check the paper.


- **Cascades** [course: some cascade models]. Adapting one to trade: *reference TBD*.
- **Weighted global efficiency** (added, implemented): [Latora & Marchiori (2001)](https://doi.org/10.1103/PhysRevLett.87.198701). With link length $\ell_{ij}=w_{\max}/w_{ij}$ and shortest directed path length $d_{ij}$,

$$
E(R)=\frac{1}{n_0(n_0-1)}\sum_{i\neq j;\,i,j\notin R}\frac{1}{d_{ij}},
$$

  where $n_0$ is the number of countries in the intact layer, so $E$ cannot rise when countries are removed. Reported relative to the intact layer. Connectivity loss among the others for a single country $c$: $\Delta E_{others}=1-E_{others}(\text{without } c)/E_{others}(\text{with } c)$.
- **Importers hit** (added, our definition): share of relevant importers $j\notin R$ (with $s^{in}_j\geq 0.001\,W$) whose retained supply $1-\sum_{i\in R}\pi_{ij}$ is below 0.5.
- **Indirect exposure** (added, our assumption, semiconductors only): $e_j=\sum_{i\in R}\pi_{ij}+\sum_{k\notin R}\pi_{kj}\sum_{i\in R}\pi_{ik}$, i.e. each intermediary passes on the removed supply in proportion to its own import share from $R$.

### E. Synthesis / multiplex

## Null models

Grouped by what each model holds fixed, from least to most. Short names are used in the Analysis tables.

### Density only

- **ER** [course]: directed $G(N,L)$ with $L$ fixed, or $G(N,p)$ with $p=L/(N(N-1))$; then **shuffle the observed weights** onto the random edges (this keeps the weight distribution).
- **WRG** (weighted random graph): [Garlaschelli (2009)](https://doi.org/10.1088/1367-2630/11/7/073005). Independent geometric weights:

$$
P(w_{ij}=w)=p^{w}(1-p),\qquad p=\frac{W}{N(N-1)+W}.
$$

  Weights are integers, so the model depends on the unit. In k USD it gives density ≈ 1, so use it only as a reciprocity baseline.

### Degrees (number of trading partners)

- **SWAP** [course: undirected double-edge swap, Weeks 2, 3, 5]: directed edge swap keeps every $k^{\mathrm{in}}_i$ and $k^{\mathrm{out}}_i$; [Erdős, Miklós & Toroczkai (2010)](https://doi.org/10.37236/338). Weights are lost in the swap, so shuffle them back. That keeps the weight distribution but not the strengths.
  *Implemented* (N2 in `analysis_layers.ipynb`, own directed swap, 5 swap attempts per link, 20 samples); in the dense all-goods layer only 6% of links can be rewired. The fixed-topology value reshuffle is used as N1.
- **DBCM** (directed binary configuration model): [Squartini & Garlaschelli (2011)](https://doi.org/10.1088/1367-2630/13/8/083001). Analytic, no sampling needed:

$$
p_{ij}=\frac{x_iy_j}{1+x_iy_j},\qquad \sum_{j\neq i}p_{ij}=k^{\mathrm{out}}_i,\qquad \sum_{j\neq i}p_{ji}=k^{\mathrm{in}}_i.
$$

### Strengths (total exports and imports)

- **NAIVE**: [Parisi, Squartini & Garlaschelli (2020)](https://doi.org/10.1088/1367-2630/ab74a7). $\hat w_{ij}=s^{\mathrm{out}}_i s^{\mathrm{in}}_j/W$. This is the null term inside $Q_d$; as a model of the whole network it is unrealistic, since every pair gets positive weight.
- **DWCM** (directed weighted configuration model): [Squartini et al. (2013)](https://doi.org/10.1038/srep02729)

$$
q_{ij}(w)=(x_iy_j)^{w}(1-x_iy_j),\qquad \langle w_{ij}\rangle=\frac{x_iy_j}{1-x_iy_j},\qquad \sum_{j\neq i}\langle w_{ij}\rangle=s^{\mathrm{out}}_i,\quad \sum_{j\neq i}\langle w_{ji}\rangle=s^{\mathrm{in}}_i.
$$

  Weights are integers, and the predicted network is far too dense ([Mastrandrea et al. 2014](https://doi.org/10.1088/1367-2630/16/4/043022)).

### Degrees and strengths

- **DECM** (enhanced configuration model): [Mastrandrea, Squartini, Fagiolo & Garlaschelli (2014)](https://doi.org/10.1088/1367-2630/16/4/043022). Undirected form shown; the directed form replaces $x_ix_j\to x^{\mathrm{out}}_ix^{\mathrm{in}}_j$ and $y_iy_j\to y^{\mathrm{out}}_iy^{\mathrm{in}}_j$:

$$
p_{ij}=\frac{x_ix_jy_iy_j}{1-y_iy_j+x_ix_jy_iy_j},\qquad \langle w_{ij}\rangle=\frac{p_{ij}}{1-y_iy_j}.
$$

  Integer weights. The NEMtropy README warns of possible DECM solver problems.
- **CReMA** (conditional reconstruction method; recommended for USD values): [Parisi, Squartini & Garlaschelli (2020)](https://doi.org/10.1088/1367-2630/ab74a7). Step 1: link probabilities $f_{ij}$ from any binary model (DBCM to fix degrees, or the density-corrected gravity prior $f_{ij}=\frac{z\,s^{\mathrm{out}}_is^{\mathrm{in}}_j}{1+z\,s^{\mathrm{out}}_is^{\mathrm{in}}_j}$ with $\sum f_{ij}=L$). Step 2: continuous, exponentially distributed weights:

$$
\langle w_{ij}\rangle=\frac{f_{ij}}{\beta^{\mathrm{out}}_i+\beta^{\mathrm{in}}_j},\qquad \sum_{j\neq i}\langle w_{ij}\rangle=s^{\mathrm{out}}_i,\qquad \sum_{j\neq i}\langle w_{ji}\rangle=s^{\mathrm{in}}_i.
$$

  Tool: NEMtropy, [Vallarano et al. (2021)](https://doi.org/10.1038/s41598-021-93830-4), <https://github.com/nicoloval/NEMtropy> (DBCM, DECM, CReMa; Python ≥ 3.10).

### Economic size and distance

- **FIT** (GDP fitness, topology only): [Almog, Squartini & Garlaschelli (2015)](https://doi.org/10.1088/1367-2630/17/1/013009), [Garlaschelli & Loffredo (2004)](https://doi.org/10.1103/PhysRevLett.93.188701). Both papers are undirected; applying it to ordered pairs is our adaptation.

$$
p_{ij}=\frac{a\,g_ig_j}{1+a\,g_ig_j},\qquad g_i=\frac{\mathrm{GDP}_i}{\sum_k\mathrm{GDP}_k},\qquad a \text{ tuned so that } \langle L\rangle=L.
$$

- **FIT-W** (two-step model with GDP-driven weights): [Almog et al. (2015)](https://doi.org/10.1088/1367-2630/17/1/013009). Undirected, integer weights; $b$ and $c$ are found by curve fitting.

$$
\langle w_{ij}\rangle=p_{ij}\frac{(1+b\,g_i^{c})(1+b\,g_j^{c})}{1+b\,g_i^{c}+b\,g_j^{c}}.
$$

- **GRAV** (gravity model with distance): form from [Almog et al. (2015)](https://doi.org/10.1088/1367-2630/17/1/013009); estimated by PPML on all ordered pairs, zeros included, following [Santos Silva & Tenreyro (2006)](https://doi.org/10.1162/rest.88.4.641).

$$
\mathbb{E}[w_{ij}]=\exp\bigl(\beta_0+\beta_1\ln\mathrm{GDP}_i+\beta_2\ln\mathrm{GDP}_j-\gamma\ln D_{ij}\bigr).
$$

  The ratio $w_{ij}/\hat w_{ij}$ shows which pairs trade more or less than size and distance predict.
- **FIT+CReMA** (our proposal): FIT as the topology prior $f_{ij}$ in CReMA. GDP decides *who* trades; the observed strengths fix *how much*.

### Open questions
- Which null models do we commit to? This has to be decided before building the shared infrastructure.
- How many samples per ensemble?
- GDP is a poor size proxy for oil exporters (reserves and production matter more). Does that rule out FIT, FIT-W and GRAV for exporter-side questions?
- Integer-weight models (WRG, DWCM, DECM) depend on the unit. Do we use only CReMA for weighted questions?

---

# Note

Pointers for a new Claude session, to save quota.

- **Never read or cat the `.gml` or the CSVs in full.** Use `head`, `wc -l`, `grep`, sampling, or small summary scripts. The basic facts of the oil network are already in the table in [Data](#data); don't recompute them.
- **Files**
  - Networks are built in `build_networks.ipynb`. HS codes: `OIL_CODE = ["270900"]`, `SEMICON_CODE = ["8541", "8542"]`, `DEFENSE_CODE = []`.
  - The GML is `network_gml/oil_network_2024.gml`. A copy, `oil_network_2024.gml`, also sits in the project root.
  - BACI: `baci_data/BACI_HS22_Y2024_V202601.csv`, `country_codes_V202601.csv`, `product_codes_HS22_V202601.csv`.
- **`analysis_framework.tex`**: read only the lines you need. It has NetworkX snippets, pitfalls and the verification notes that this file leaves out.

  | Topic | Lines |
  |---|---|
  | data and notation | 69–101 |
  | overview table | 103–134 |
  | strength / blend | 139–163 |
  | betweenness (the `dist` pitfall) | 165–203 |
  | PageRank / CheiRank | 205–239 |
  | weighted reciprocity | 241–277 |
  | import dependency | 279–307 |
  | bow-tie (code) | 309–344 |
  | delivered volume | 346–390 |
  | Louvain | 392–422 |
  | null models: ER | 430–451 |
  | null models: edge swap (2 NetworkX pitfalls) and DBCM | 453–479 |
  | null models: strengths (NAIVE, DWCM, DECM, CReMA, NEMtropy) | 481–543 |
  | null models: GDP / gravity | 545–591 |
  | metric × null-model table | 593–620 |
  | extra datasets (GeoDist, WDI API URL, missing GDP) | 622–658 |
  | level of analysis | 660–689 |
  | verification log | 704– |

  Line numbers are as of 2026-12-05. If the tex has changed since, find a section with `grep -n 'subsection' analysis_framework.tex`.
- **TA notebooks** (`ref_solution_notebooks/`) contain base64 images, so don't read them whole. Extract the markdown cells only:
  `python3 -c "import json,sys;[print(''.join(c['source'])) for c in json.load(open(sys.argv[1]))['cells'] if c['cell_type']=='markdown']" <notebook>`
  - Week 2: assortativity, $k_{nn}$, degree-preserving swap, ensemble z-score (Question 6)
  - Week 3: centrality comparison, Spearman/Kendall, per-node null comparison, rank disagreements
  - Week 4: ER and Watts–Strogatz as null models
  - Week 5: communities against a swap ensemble (the degenerate-null case)
  - Week 6: preferential attachment, log-binning, power-law fit
  - Week 7: random and targeted removal, replicates
- **References**: the tex citations were checked against the papers; their OpenAlex counts are in the tex. Anything marked *TBD* here is not yet checked. The Shahnazi formulas were transcribed from a screenshot of the paper's table; the surrounding text (the instability term, binary vs weighted) has not been read yet.
  - SIPRI subsection: the SIPRI quotes were checked on the sources-and-methods page (2026-12-05), and the Lebacher et al. quote on arXiv:1803.03536. The Åkerman & Larsson Seim quotes come from their Data section; the publisher page blocks automated access, so they can't be re-fetched. OpenAlex citation counts: Åkerman & Larsson Seim 174, Lebacher et al. 10.
- **Environment**: NetworkX 3.6.1. NEMtropy needs Python ≥ 3.10; check the environment before installing.
