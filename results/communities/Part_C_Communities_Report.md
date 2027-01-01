## Part C — Community structure in strategic trade networks

### C.1 Research question and design

How strongly does trade concentrate within groups of countries, given their numbers of partners and total imports and exports? We analyze the ten BACI networks for 2024. The upstream aggregate shares products with three semiconductor layers. All goods includes every sector under study.

We remove isolates in each graph and optimize directed modularity at $\gamma=1$ with Louvain. We select the largest Q across the same five seeds for every observed and simulated graph. Each graph contributes one optimized statistic. Binary Q gives every trade link unit weight. Weighted Q uses trade in thousands of USD.

$$Q = \sum_c\left(\frac{W_c}{W}-\frac{s_c^{out}s_c^{in}}{W^2}\right),\qquad \Delta Q_M=Q_{obs}-\frac{1}{400}\sum_{r=1}^{400} Q_{M,r}.$$

Here $W_c$ is within-community trade, $W$ is total trade, and the two strengths sum exports and imports of the countries in community $c$. The internal modularity term is evaluated separately for each graph. The simulation asks how unusual the optimized Q is relative to each fitted benchmark.

DBCM provides the binary reference. CReMA is the primary weighted reference. The second weighted reference uses the proportional allocation in Part D, inspired by Cimini et al. (2015) and the conditional exponential construction in Parisi et al. (2020). All use the same fitted link probabilities $p_{ij}$ and draw links independently across realizations. Conditional on a link, CReMA uses exponential mean $1/(\beta_i^{out}+\beta_j^{in})$. The proportional model balances expected flows $E_{ij}=a_i b_j$ off the diagonal to the observed margins and uses conditional exponential mean $E_{ij}/p_{ij}$ for $p_{ij}>0$. This gives expected flow $E_{ij}$. Both models reproduce degree and strength targets in expectation. They allocate expected trade differently across partners.

For each of the 30 model–layer combinations, we compare the observed statistic with 400 simulations. Each inclusive tail uses $(k+1)/401$. We double the smaller tail, cap at 1 and apply Benjamini–Hochberg (BH) to the ten layers separately for each model, as in Part D. A weighted finding meets the group criterion when both adjusted p-values are below 0.05 and both excesses have the same nonzero sign. This is a sensitivity rule. It provides no joint false discovery rate guarantee. Only Q informs the decision. NMI describes partition agreement.

### C.2 Modularity by layer

The table reports the weighted Q of the observed graph, its excess over each weighted benchmark and the corresponding BH-adjusted p-values. The final column is a supplementary check described in C.4.

| Layer | Q observed | Δ CReMA | BH p | Δ proportional | BH p | Group criterion | Joint Holm p |
| --- | --- | --- | --- | --- | --- | --- | --- |
| all_goods | 0.274 | 0.048 | 0.3554 | 0.184 | 0.0100 | proportional only | 1.00000 |
| oil_crude | 0.400 | 0.084 | 0.0665 | 0.105 | 0.0143 | proportional only | 0.19950 |
| oil_refined | 0.451 | 0.287 | 0.0100 | 0.323 | 0.0100 | positive against both | 0.04988 |
| semi_polysilicon | 0.187 | -0.005 | 0.9726 | 0.009 | 0.8429 | neither passes | 1.00000 |
| semi_wafers | 0.137 | 0.000 | 0.9726 | 0.023 | 0.5486 | neither passes | 1.00000 |
| semi_equipment | 0.049 | -0.101 | 0.0100 | -0.069 | 0.0143 | negative against both | 0.05985 |
| semi_chips | 0.116 | -0.051 | 0.1568 | 0.011 | 0.7315 | neither passes | 1.00000 |
| semi_upstream | 0.042 | -0.104 | 0.0100 | -0.070 | 0.0100 | negative against both | 0.04988 |
| def_military | 0.359 | 0.138 | 0.0100 | 0.191 | 0.0100 | positive against both | 0.04988 |
| def_ammunition_explosives | 0.402 | 0.141 | 0.0100 | 0.227 | 0.0100 | positive against both | 0.04988 |

**Above both weighted references.** `oil_refined`, `def_military`, `def_ammunition_explosives`. Higher optimized modularity means that the value of trade is more concentrated within the detected groups than these two fitted models typically produce.

**Below both weighted references.** `semi_equipment`, `semi_upstream`. Lower modularity than the benchmarks can coexist with a positive raw Q. The upstream aggregate includes equipment and shares some of the same trade flows.

**Threshold sensitivity.** Only the proportional reference passes for `all_goods`, `oil_crude`. A difference in threshold decisions does not establish a statistically significant difference between the two models.

**Further comparisons.** Neither reference passes for `semi_polysilicon`, `semi_wafers`, `semi_chips`.  Failure to pass does not establish absence of structure.

![Weighted excess modularity](../../figures/communities/excess_Q_weighted_both_models.png)

*Figure C1. Observed weighted Q minus the mean of the optimized null distribution. The horizontal position shows effect size. Filled markers indicate a model-specific BH-adjusted p below 0.05.*

**Binary comparison.** The binary excess is positive with BH-adjusted p below 0.05 for `oil_crude`, `oil_refined`, `semi_polysilicon`, `semi_wafers`, `semi_equipment`, `semi_chips`, `semi_upstream`, `def_military`, `def_ammunition_explosives`. It is negative and passes this threshold for `all_goods`.

| Layer | Binary Q | Mean DBCM Q | Δ DBCM | BH p |
| --- | --- | --- | --- | --- |
| all_goods | 0.051 | 0.053 | -0.002 | 0.0399 |
| oil_crude | 0.246 | 0.156 | 0.091 | 0.0055 |
| oil_refined | 0.132 | 0.058 | 0.075 | 0.0055 |
| semi_polysilicon | 0.237 | 0.161 | 0.076 | 0.0055 |
| semi_wafers | 0.153 | 0.102 | 0.051 | 0.0055 |
| semi_equipment | 0.125 | 0.085 | 0.040 | 0.0055 |
| semi_chips | 0.085 | 0.066 | 0.019 | 0.0055 |
| semi_upstream | 0.129 | 0.083 | 0.045 | 0.0055 |
| def_military | 0.150 | 0.091 | 0.059 | 0.0055 |
| def_ammunition_explosives | 0.168 | 0.087 | 0.081 | 0.0055 |

![Binary excess modularity](../../figures/communities/excess_Q_binary.png)

*Figure C2. Excess modularity when every recorded trade link receives equal weight.*

### C.3 Geography and cross-layer agreement

We use $2I(X;Y)/(H(X)+H(Y))$ for normalized mutual information (NMI). Each country counts once. Two constant partitions get 1 by convention. The set of countries is the intersection of the active sets being compared. Within a draw we restrict the observed and null labels to exactly the same set. The raw NMI uses all observed countries common to the pair. For the excess we average paired differences across draws. The raw column can therefore differ from the observed term underlying the excess.

The shared mapping covers 226 nodes in 7 World Bank regions with 18 manual assignments. All-goods labels stay fixed for sector-to-baseline comparisons. Other layer pairs use independently simulated graphs with a common draw index. This comparison describes agreement under independent layers. It does not isolate a causal role for geography or test the dependence between layers.

| Layer | Raw region | Raw all goods | Region Δ CReMA | Region Δ prop. | All goods Δ CReMA | All goods Δ prop. |
| --- | --- | --- | --- | --- | --- | --- |
| all_goods | 0.344 | — | 0.273 | 0.319 | — | — |
| oil_crude | 0.335 | 0.300 | 0.285 | 0.289 | 0.294 | 0.300 |
| oil_refined | 0.543 | 0.389 | 0.482 | 0.503 | 0.367 | 0.374 |
| semi_polysilicon | 0.202 | 0.177 | 0.136 | 0.152 | 0.128 | 0.145 |
| semi_wafers | 0.220 | 0.201 | 0.171 | 0.196 | 0.169 | 0.192 |
| semi_equipment | 0.091 | 0.069 | 0.049 | 0.071 | 0.055 | 0.064 |
| semi_chips | 0.163 | 0.141 | 0.105 | 0.146 | 0.112 | 0.132 |
| semi_upstream | 0.113 | 0.123 | 0.072 | 0.096 | 0.105 | 0.116 |
| def_military | 0.112 | 0.086 | 0.071 | 0.077 | 0.074 | 0.075 |
| def_ammunition_explosives | 0.186 | 0.144 | 0.157 | 0.155 | 0.130 | 0.131 |

Among the sector layers, `oil_refined` has the highest raw geographic NMI (0.543). Its matched excess is 0.482 under CReMA and 0.503 under the proportional benchmark. The raw geographic values for military goods and ammunition/explosives are 0.112 and 0.186.

| Layer A | Layer B | Shared countries | Raw NMI | Δ CReMA | Δ proportional |
| --- | --- | --- | --- | --- | --- |
| oil_crude | oil_refined | 167 | 0.348 | 0.316 | 0.318 |
| def_military | def_ammunition_explosives | 199 | 0.122 | 0.080 | 0.097 |
| semi_equipment | semi_upstream | 198 | 0.582 | 0.491 | 0.572 |

The last pair shares underlying products. Excesses are descriptive, particularly where the active country sets change across draws. Per-comparison support ranges are in `null_summary.csv`.

### C.4 Sensitivity and simulation uncertainty

The group criterion checks two model-specific BH decisions. As an additional review, for each direction we take the larger of the two one-sided p-values. We double the smaller of those two maxima, cap at one and use Holm across ten layers. This conservative check allows dependence between layers given valid component p-values. The models are fitted to the same observation. These p-values measure extremeness against the fitted benchmarks and do not account for the estimation of the constraints. The choice of an additional benchmark followed preliminary inspection of trade patterns, so the comparison is exploratory.

The joint sensitivity check passes for `oil_refined`, `semi_upstream`, `def_military`, `def_ammunition_explosives`. The set passing the group criterion alone is `semi_equipment`. The smallest possible two-sided Monte Carlo p-value is 2/401. The minimum Holm-adjusted value is 20/401 (0.04988). Four hundred draws provide limited precision at this cutoff. At 200 draws this supplementary rule cannot reject at 5% for ten layers.

We compare the first 200 simulations with all 400. These are nested prefixes. Monte Carlo standard errors for ΔQ, null quantiles, inclusive tail counts and pointwise exact binomial intervals for each simulated tail probability are in `Q_monte_carlo_diagnostics.csv`. The intervals measure simulation uncertainty and do not cover the BH-adjusted values.

**CReMA.** The largest absolute change in ΔQ from 200 to 400 draws is 0.0051. All ten BH decisions stayed the same.

**DBCM.** The largest absolute change in ΔQ from 200 to 400 draws is 0.0001. All ten BH decisions stayed the same.

**Proportional.** The largest absolute change in ΔQ from 200 to 400 draws is 0.0043. All ten BH decisions stayed the same.

Across the analytic checks, the largest absolute degree error is 1.1e-07 and the largest relative error for positive strengths is 9.6e-05. Realized sample means fluctuate around these expectations. For proportional strengths the largest country-level relative deviation of a 400-draw mean is 81.0%. Relative deviations can be large for small flows. Detailed diagnostics are in `null_constraint_diagnostics.csv`.

We compare all ten pairs of seed-specific partitions. We also vary resolution, use log-transformed weights in thousands of USD and sum trade in both directions for an undirected projection. The final column compares directed Louvain with weighted label propagation on that projection, so direction and algorithm both change.

| Layer | Mean seed NMI | Min seed NMI | NMI γ=0.75 | NMI γ=1.25 | Log weights | Undirected | Label prop. |
| --- | --- | --- | --- | --- | --- | --- | --- |
| all_goods | 0.852 | 0.724 | 0.643 | 0.681 | 0.364 | 0.975 | 0.157 |
| oil_crude | 0.893 | 0.813 | 0.650 | 0.742 | 0.401 | 0.946 | 0.660 |
| oil_refined | 0.890 | 0.801 | 0.794 | 0.908 | 0.528 | 0.947 | 0.578 |
| semi_polysilicon | 1.000 | 1.000 | 0.898 | 0.728 | 0.317 | 1.000 | 0.393 |
| semi_wafers | 0.963 | 0.908 | 0.924 | 0.778 | 0.418 | 0.978 | 0.539 |
| semi_equipment | 0.627 | 0.448 | 0.185 | 0.710 | 0.293 | 0.678 | 0.077 |
| semi_chips | 1.000 | 1.000 | 0.250 | 0.857 | 0.086 | 0.526 | 0.000 |
| semi_upstream | 0.757 | 0.619 | 0.139 | 0.591 | 0.342 | 0.389 | 0.060 |
| def_military | 0.975 | 0.958 | 0.684 | 0.864 | 0.227 | 1.000 | 0.588 |
| def_ammunition_explosives | 0.800 | 0.619 | 0.714 | 0.772 | 0.229 | 0.983 | 0.203 |

For chips, mean seed NMI is 1.000 and agreement with the log-weight solution is 0.086. For equipment, mean seed agreement is 0.627. Stability across optimizer starts, stability under transformations and departure from a null model answer different questions.

### C.5 Limitations

**Temporal coverage.** The analysis is based on a single year (2024) of recorded BACI trade. It therefore cannot establish whether community structures persist over time, how they evolve, or how they respond to geopolitical and economic shocks. A longitudinal analysis would be necessary to distinguish persistent structural characteristics from temporary trading patterns.

**Defense product classification and coverage.** HS 2022 categories identify products rather than their final users or purposes. Consequently, military and civilian applications cannot always be distinguished at the six-digit level.

Despite its name, the `def_military` layer is not exclusively military. Alongside seven military-specific HS6 categories, it includes the entire heading `8806` (unmanned aircraft), comprising:

- `880610`
- `880621`, `880622`, `880623`, `880624`, `880629`
- `880691`, `880692`, `880693`, `880694`, `880699`

These categories do not generally distinguish civilian from military applications.

The separate `def_ammunition_explosives` layer also includes categories with potentially military, civilian, sporting or industrial applications:

- `930621`, `930629`: shotgun cartridges, associated parts and air-gun pellets.
- `930630`: other cartridges and related parts.
- `930690`: other munitions and projectiles.
- `360100`: propellant powders.
- `360200`: prepared explosives.
- `360310`, `360320`, `360330`, `360340`, `360350`, `360360`: fuses, caps, igniters and detonators.

The military share of these categories cannot be reliably isolated at HS6 level. The codes listed above describe the selected product categories and do not imply that every individual code has positive recorded trade in 2024.

Conversely, major military products, including combat aircraft under heading `8802` and certain military electronics, cannot be reliably distinguished from civilian products and are not included as dedicated categories.

Confidential, unreported or aggregated trade may further reduce coverage, particularly in the defense sector.

Consequently, the defense layers represent selected recorded product flows rather than total military transfers, military capabilities or verified military procurement relationships.

The implemented layer definitions are documented in `network_gml/layers.csv`, while `docs/defense_dataset_selection.md` provides the classification rationale for the narrower seven-code military-specific selection.

**Data aggregation and economic interpretation.** Country-level annual trade networks aggregate heterogeneous products and transactions, concealing differences between individual products, firms, supply chains, re-exports and final users.

Monetary trade values do not directly measure physical quantities, technological dependence, substitutability or strategic importance. Similarly, an absent recorded trade link does not necessarily establish the absence of an underlying commercial relationship.

Differences in network size, density, product scope and active-country sets also affect the comparability of raw modularity and NMI across layers. The corresponding null-model results and country support must therefore be considered when interpreting these metrics.

**Overlapping layers and reference networks.** The combined semiconductor upstream layer overlaps its three constituent input layers: polysilicon, wafers and equipment. It represents an alternative aggregation rather than an independent production stage.

Similarly, the all-goods network includes the strategic products under investigation. Its partition serves as a descriptive reference for general trade organization rather than an independent control group.

Cross-layer agreement involving overlapping product categories may therefore partly reflect shared underlying transactions.

**Community detection methodology.** Louvain is a heuristic modularity-maximization algorithm and does not guarantee identification of a globally optimal or unique partition.

Different random seeds, resolution parameters, weight transformations and alternative algorithms may produce different community assignments.

Agreement across five random seeds provides evidence of stability under the selected configuration, but does not establish that the resulting partition is unique or universally stable.

Furthermore, modularity maximization is subject to a resolution limit, potentially obscuring smaller communities. Individual country memberships should therefore not be interpreted as definitive classifications.

**Null models and statistical inference.** DBCM, CReMA and the proportional model preserve the specified node-level constraints in expectation but do not explicitly account for geographic proximity, transport costs, trade agreements, product substitution or dependencies between layers.

Excess modularity consequently measures deviations from these particular reference models, rather than the causal effects of specific economic or geopolitical mechanisms.

The proportional reference changes expected bilateral flows while keeping the fitted constraints. It is an additional sensitivity benchmark, not an independent replication or a replacement for CReMA. Statistical inference is conditional on the fitted null models. Uncertainty in the estimated model parameters is not propagated, and the use of 400 realizations per layer and model limits Monte Carlo precision.

All geographic and cross-layer NMI comparisons are descriptive. The matched set can vary across draws and models.

**Geographic classification.** The shared mapping supplements the World Bank FY2027 regions with manual assignments.

However, broad regional categories do not capture bilateral geographic distances, transport infrastructure, political relationships or differences within regions. Geographic NMI may therefore depend on the selected regional classification.

Community membership and geographic agreement cannot establish political alliances or causal relationships.

**Relationship to network resilience.** Community structure alone does not determine network resilience. Highly modular networks are not necessarily more or less resilient than networks with weaker community structure.

The consequences of trade disruptions depend on the shock scenario, network connectivity, trade volumes, substitutability and the capacity to redirect flows.

Vulnerability must therefore be assessed separately through the project's robustness analysis rather than inferred directly from modularity or community membership.



### C.6 Conclusion

The binary comparison finds positive excess for 9 of the 9 sector layers including the overlapping aggregate. The two weighted comparisons agree on positive excess for `oil_refined`, `def_military`, `def_ammunition_explosives` and negative excess for `semi_equipment`, `semi_upstream`. These findings concern an optimized graph statistic. They do not establish that each individual community is significant or that country membership is unique.

For example, the equipment layer has binary excess +0.040. Its weighted excess is -0.101 against CReMA and -0.069 against the proportional model (joint Holm p = 0.05985). The low seed agreement for this layer warrants caution when naming individual countries in a group.

The distinction is economically relevant. Binary modularity treats each buyer–seller connection equally. Weighted modularity emphasizes large trade flows. Shared regional labels and overlap with all-goods trade help describe the observed groups but do not identify their underlying causes.

### C.7 References



**Academic literature**

- Leicht, E. A., & Newman, M. E. J. (2008). Community Structure in Directed Networks. *Physical Review Letters*, 100(11), 118703. https://doi.org/10.1103/PhysRevLett.100.118703

- Dugué, N., & Perez, A. (2022). Direction matters in complex networks: A theoretical and applied study for greedy modularity optimization. *Physica A: Statistical Mechanics and its Applications*, 603, 127798. https://doi.org/10.1016/j.physa.2022.127798

- Gaulier, G., & Zignago, S. (2010). BACI: International Trade Database at the Product-Level. The 1994–2007 Version. *CEPII Working Paper*, No. 2010-23.

- Cimini, G., Squartini, T., Garlaschelli, D., & Gabrielli, A. (2015). Systemic risk analysis on reconstructed economic and financial networks. *Scientific Reports*, 5, 15758. https://doi.org/10.1038/srep15758

- Parisi, F., Squartini, T., & Garlaschelli, D. (2020). A faster horse on a safer trail: generalized inference for the efficient reconstruction of weighted networks. *New Journal of Physics*, 22, 053053. https://doi.org/10.1088/1367-2630/ab74a7

- Benjamini, Y., & Hochberg, Y. (1995). Controlling the false discovery rate. *Journal of the Royal Statistical Society B*, 57, 289–300. https://doi.org/10.1111/j.2517-6161.1995.tb02031.x

- Holm, S. (1979). A simple sequentially rejective multiple test procedure. *Scandinavian Journal of Statistics*, 6, 65–70.

- Phipson, B., & Smyth, G. K. (2010). Permutation p-values should never be zero. *Statistical Applications in Genetics and Molecular Biology*, 9, Article 39. https://doi.org/10.2202/1544-6115.1585

**Data sources**

- CEPII. BACI International Trade Database, HS 2022, release V202601, reference year 2024.

- World Bank. Country and Lending Groups, FY2027 regional classification, supplemented by the project's manual geographic assignments (`network_gml/regions_wb.csv`).

**Course materials**

- University of Zurich (2026). Network Science, Lecture 5: Communities.

**Project documentation**

- `README.md`
- `docs/layer_candidates.md`
- `docs/defense_dataset_selection.md`
- `docs/defense_hs22_selection.csv`
- `docs/null_models.md`
- `network_gml/layers.csv`
- `build_null_models.ipynb`
- `src/null_models.py` and `src/robustness.py`
