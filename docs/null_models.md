# Null models for the strategic trade networks

Companion to [planning.md](../planning.md), section **Null models**. *Numbers in brackets refer to the [References](#7-references) (section 7).*

## 1. Conclusion

We propose two maximum-entropy null models with local constraints [1], which are nested:

- **(a) DBCM**, the directed binary configuration model [2]. It fixes each country's numbers of import and export partners (in- and out-degrees). Binary metrics are tested against it.
- **(b) CReMA with the DBCM as its binary step** [3]. It draws the links from (a), then places continuous weights (drawn from exponential distribution) so that each country's total imports and exports (in- and out-strengths) are also matched. Weighted metrics are tested against it.

Because the binary part of (b) *is* (a), one fitted model serves every metric. For each property, the question becomes: is it explained by countries' numbers of partners, by partners plus total trade, or by neither? Both models are implemented in NEMtropy [4], which uses the DBCM as CReMA's default binary step for directed networks. Both constraints fix values on average over the ensemble, not exactly.

**Terms.**
- *Entropy.* Among all probability distributions over networks whose averages match the chosen constraints (here degrees, strengths), maximum entropy selects the one that is otherwise maximally random (the least biased one) [1]. These distributions form the *exponential random graph* family [1].
- *Likelihood.* Each constraint has one parameter. The parameters are fitted by maximising the likelihood of the observed network, which makes the ensemble averages of the constraints equal to their observed values [1].
- *Exponential distribution.* In (b), the value of an existing link $i\to j$ is exponentially distributed with link-specific mean $1/(\beta^{\mathrm{out}}_i+\beta^{\mathrm{in}}_j)$ [3]. This is the maximum-entropy distribution for a non-negative continuous value with a given mean [3], not an assumption about the data. Since the means differ widely between links, the resulting distribution of all link values can still be heavy-tailed. It is unrelated to the exponential *family* above.
- *Fitness.* A node "mass" (for example GDP or strength) assumed to determine link probabilities, e.g. $p_{ij}=zs_is_j/(1+zs_is_j)$; it is used when degrees are unknown [1, 5]. Our proposal uses the observed degrees directly and needs no fitness. It is unrelated to the Fitness of economic complexity [6].

**A second weighted model: (c) the proportional model** (`src/robustness.py`, `proportional_sampler`, written for part D).
- *Why.* In (b) the two parameters of a link are added, $\langle w_{ij}\rangle\propto1/(\beta^{\mathrm{out}}_i+\beta^{\mathrm{in}}_j)$, so the larger one (the smaller country) sets the value. A small importer then buys about the same amount from every supplier, and the big exporters reach their totals only through the few biggest importers. In `all_goods`, CReMA sends 60% of China's exports to the USA, against 13% in the data (`analysis_robustness.ipynb` §3). A CReMA z-score of a metric that depends on who trades with whom can partly reflect this pattern.
- *What.* Links as in (a), so the same as in (b). The expected flow is proportional to exporter size times importer size, $\langle w_{ij}\rangle=a_ib_j$ ($i\ne j$), with $a_i, b_j$ fitted by iterative proportional fitting so that every observed out- and in-strength is matched. Given a link, the value is exponential with mean $a_ib_j/p_{ij}$, so degrees and strengths are kept on average, as in (b). Only the rule that spreads a country's totals over its links differs.
- *Source.* The weight rule is that of [5] (eq. 4, $w_{ij}=s^{\mathrm{out}}_is^{\mathrm{in}}_j/(Wp_{ij})$ on a link, so $\langle w_{ij}\rangle=s^{\mathrm{out}}_is^{\mathrm{in}}_j/W$), adapted: DBCM links instead of fitness-based ones, random exponential values instead of fixed ones, and a fit without self-loops instead of the plain product.
- *Use.* (c) is a check alongside (b), not a replacement (section 5). A weighted deviation is interpreted only if it is significant in the same direction against (b) and (c). Parts A and D both use this rule. Samples are not stored; `proportional_sampler(layer)` draws sample $i$ with seed `[42, crc32(layer), i]`.

## 2. Optional lower step: N2

**What it is.** N2 keeps each country's degrees and fills the links with the observed trade values in random order. Countries' strengths are therefore *not* fixed.

**What it adds.** For weighted metrics, N2 sits between (a), which has no weights, and (b). A result that is significant against N2 but not against (b) is explained by countries' total trade ("big traders are big"); one that is significant against both is not.

**Against having it.** It is one more model to explain. Moving from N2 to (b) changes two things at once: the strengths are fixed, and the observed values are replaced by exponentially distributed ones [3]. The difference is therefore not purely an effect of the strengths. Without N2, weighted metrics are tested against (b) only, which the literature supports (section 3).

**Two variants.**

| | V1: edge swap + value reshuffle (current, `analysis_layers.ipynb`) | V2: links sampled from the DBCM + value reshuffle |
|---|---|---|
| Pro | Already implemented. Degrees are fixed exactly. Keeps the observed value distribution exactly. | Same family as (a) and (b), so the three steps differ only in their constraints. NEMtropy already samples the links [2, 4]; independent samples, no Markov chain to tune. |
| Con | A different family: edge swaps fix degrees exactly, (a) and (b) fix them on average, and with degree constraints the two ensembles are provably not equivalent [2, 7]. The swap must stay within simple graphs and mix well [8]. Slow; in the dense all-goods layer only 6% of links can be rewired. | New code. The number of links varies between samples, so the observed values must be resampled with replacement rather than permuted. Degrees are matched only on average. |

## 3. Why this conclusion

- **Framework.** Maximum-entropy ensembles with local constraints are the standard way to build null models that keep chosen properties and are otherwise as random as possible [1]. The exponential weights in (b) follow from this principle, not from the shape of the data (section 1, *Terms*) [3].
- **Degrees matter, strengths alone do not.** In the world trade network, the degrees explain the higher-order binary structure [9]. The strengths alone do not explain the weighted structure [10], and they predict far too dense a network, almost fully connected whatever the observed density [1, 11]. So "even in weighted analyses the binary structure plays an important role" [1], and the degrees carry information that the strengths do not [11].
- **Degrees + strengths are enough in commodity layers.** A model fixing both reproduces almost 100 commodity layers of world trade well [12], the closest published analogue of our oil, semiconductor and defense layers.
- **Economic meaning.** The degree is the extensive margin (number of partners) and the strength is total trade, so (a) and (b) ask economically meaningful questions [12].
- **Why CReMA rather than DECM.** CReMA takes any binary model as input and adds exponentially distributed weights; this family is the most reliable by a generalised likelihood criterion [3]. Continuous weights of this kind have been tested on world trade [13] and applied to 187 commodity layers of a production network [14]. They do not depend on the unit (k USD, USD, SIPRI TIV), unlike integer-weight models such as the DECM, whose weights are non-negative integers with a geometric distribution [1, 11] (NEMtropy samples them with `np.random.geometric`, CReMA's with `np.random.exponential` [4]) and whose solver NEMtropy flags as possibly unstable [4].
- **Used outside the originating group.** An independent study of 16 energy trade networks found fitness-based reconstruction methods of this school to perform best [5, 15].

## 4. Implementation checks

1. The expected degrees $\sum_j p_{ij}$ and strengths $\sum_j \langle w_{ij}\rangle$ match the observed ones; report the maximum absolute error.
2. Recompute $p_{ij}=x_iy_j/(1+x_iy_j)$ and $\langle w_{ij}\rangle=p_{ij}/(\beta^{\mathrm{out}}_i+\beta^{\mathrm{in}}_j)$ from NEMtropy's fitted parameters with NumPy.
3. On the samples, the average degrees and strengths are close to the observed ones, and z-scores are stable when the number of samples doubles [2].
4. Rescaling the unit (k USD → USD) leaves the CReMA z-scores unchanged.

**Proportional model (c).** Run on 2026-12-29 on all ten layers with samples $i=0,\dots,399$, the samples parts A and D use.

5. *Fit.* $a_ib_j$ matches every observed out- and in-strength; the largest error is $1.7\cdot10^{-10}$ of the layer's total value $W$. The diagonal is 0.
6. *Strengths on the samples.* For countries with at least 0.1% of $W$, the largest relative error of the mean strength over the 400 samples is 0.03–0.15 per layer (CReMA: 0.03–0.17). The largest standardised error $|\langle s_i\rangle-s_i|/(\sigma_i/\sqrt{400})$ is 2.9–3.8 in seven layers, about as for CReMA (2.7–3.9 in all ten). It exceeds 4 in four country–side pairs (`semi_wafers`, `semi_equipment`, `semi_upstream`; at most 5.6). These are very small countries (about $10^{-8}$ of $W$) whose sampled strength is strongly skewed, because their expected flows sit on links with small $p_{ij}$. With 4,000 samples the maximum falls to 2.4–3.5 in the layers checked (`semi_wafers`, `semi_equipment`, `semi_chips`). This is sampling noise, as expected, since $\langle w_{ij}\rangle=a_ib_j$ holds exactly.
7. *Spread.* The median coefficient of variation of the top-10 exporters' sampled strengths is 0.17–0.67 per layer (CReMA: 0.20–0.50).
8. *Tails.* Dividing by $p_{ij}$ creates no extreme values: links with $p_{ij}<0.1$ carry at most 2.3% of the expected trade, and the largest link of a sample (median over samples) is 0.50–1.33 times the largest observed flow (CReMA: 0.83–3.75).
9. *Node order and form.* The node order equals that of the observed layer, the DBCM fit and the CReMA ensemble (`ens.nodes`). Every sample has a zero diagonal and no negative value.
10. *Deterministic samples.* `proportional_sampler(layer)(i)` returns the same matrix on every call and in a new sampler.

## 5. Limitations

- **Strengths-only models are not tested on our layers;** they are left out on the evidence of [10, 11].
- **Reciprocity is measured, not fixed.** Directed triadic patterns in trade are explained only once reciprocated links are fixed as well [16], so an excess of directed clustering may partly reflect reciprocity.
- **Single-commodity layers may show little structure.** Most single-commodity layers of a production network show no significant triadic motif, while the aggregate network does [14].
- **Dense layers leave the null models little room.** In the all-goods layer almost every pair trades, so small z-scores there do not mean "no structure".
- **One school.** Nearly all methods papers come from one group of authors; outside it, the uptake found is mostly in reconstructing networks from partial data [15].
- **The proportional model (c) is not maximum-entropy.** Its rule $\langle w_{ij}\rangle=a_ib_j$ is a chosen formula, whereas the exponential weights of (b) follow from maximum entropy [3]. This is why (c) is a check alongside (b), not a replacement.
- **Both weighted models draw exponential values.** Observed trade values span many more orders of magnitude, so neither model reproduces their spread; metrics sensitive to it (e.g. weighted clustering) must be read with this in mind (`analysis_global_structure.ipynb` §6).
- **Existing results.** Part A (`analysis_global_structure.ipynb`) tests binary metrics against (a) and weighted metrics against (b) and (c).

## 6. Out of scope

- **GDP and gravity null models** (FIT, GRAV in planning.md). These use outside information rather than local constraints. Gravity reproduces the trade values only when the observed links are given [17]; see also [18, 19].
- **Significance of single links** (backbone extraction) [20, 21].
- **Multiplex (part E):** overlap between layers measured against degree- and strength-preserving null models [22]; see also [1, 12].
- **Further reading on reconstruction methods** [23].
- **Economic complexity** (country–product matrix; Hidalgo vs Pietronero) [6, 24]. A degrees-only bipartite null model reproduces the matrix's nestedness [25].

## 7. References

In order of first citation. **Check tags:** `(Claude) verified: abstract / full text / code` means Claude checked the claim against that source; `(Claude) unverified` means it was not checked. The tags have not yet been checked by the authors. For every reference, Claude checked that it exists and that the DOI, authors and year match (Crossref, OpenAlex). Citation counts are from OpenAlex, 2026-12-09.

1. Cimini, Squartini, Saracco, Garlaschelli, Gabrielli & Caldarelli (2019). The statistical physics of real-world networks. *Nature Reviews Physics* 1, 58–71. [doi](https://doi.org/10.1038/s42254-018-0002-6) · [arXiv](https://arxiv.org/abs/1810.05095) · 478 cit.
   - §1, §3: maximum-entropy null models from local constraints. `verified: abstract`
   - §3: "even in weighted analyses the binary structure plays an important role, irreducible to what local weighted properties can explain". `verified: full text`
   - §6: section on multiplex networks. `verified: full text`
   - §1: maximum (Shannon) entropy, likelihood fit matching ensemble averages to observed constraints (eq. 3), exponential random graphs, fitness ansatz (eq. 6). `verified: full text`
   - §3: the WCM does not reproduce the link density; reconstruction from strengths alone is "almost fully connected — whatever the link density of the original network". `verified: full text`
   - §3: ECM weight distribution given "considering integer weights" (geometric). `verified: full text`
2. Squartini, Mastrandrea & Garlaschelli (2015). Unbiased sampling of network ensembles. *New J. Phys.* 17, 023052. [doi](https://doi.org/10.1088/1367-2630/17/2/023052) · [arXiv](https://arxiv.org/abs/1406.1197) · 130 cit.
   - §1, §3: source of the DBCM `verified: full text / github readme`
   - §2, §4: unbiased sampling from canonical ensembles ("Max & Sam"), including degree–strength constraints; microcanonical and canonical versions are not equivalent. `verified: abstract`
3. Parisi, Squartini & Garlaschelli (2020). A faster horse on a safer trail: generalized inference for the efficient reconstruction of weighted networks. *New J. Phys.* 22, 053053. [doi](https://doi.org/10.1088/1367-2630/ab74a7) · [arXiv](https://arxiv.org/abs/1811.09829)
   - §1: CReMA takes any binary model as input and places weights conditional on it, including on a known topology. `verified: abstract`
   - §3: exponential weights on the best binary model are the most reliable by generalised likelihood. `verified: abstract`
   - §2, §3, §4: unit independence of CReMA. `verified: empirically`
   - uses the likelihood method
   - §1: given a link, its weight is exponential with rate $\beta^{\mathrm{out}}_i+\beta^{\mathrm{in}}_j$ (eqs. III.11–III.12); "the exponential distribution follows from the maximization of the entropy subject to a constraint on the mean value". `verified: full text`
4. Vallarano, Bruno, Marchese, Trapani, Saracco, Cimini, Zanon & Squartini (2021). Fast and scalable likelihood maximization for exponential random graph models with local constraints. *Sci. Rep.* 11, 15227. [doi](https://doi.org/10.1038/s41598-021-93830-4) · [NEMtropy](https://github.com/nicoloval/NEMtropy)
   - §1: NEMtropy implements DBCM, DECM and CReMA; directed CReMA uses the DBCM (`adjacency="dcm"`) by default. `(Claude) verified: code`
   - §2: ensemble sampler. `(Claude) verified: code`
   - §3: README warns of possible DECM solver problems. `verified: code`
   - §3: the DECM sampler draws geometric (integer) weights, the CReMA sampler exponential ones (`ensemble_generator.py`: `is_a_link_decm`, `is_a_link_crema_decm_det`). `verified: code`
5. Cimini, Squartini, Garlaschelli & Gabrielli (2015). Systemic risk analysis on reconstructed economic and financial networks. *Sci. Rep.* 5, 15758. [doi](https://doi.org/10.1038/srep15758) · 202 cit.
   - §3: the method labelled "Cimi" in [15]. `verified`
   - §1: example of the fitness ansatz. `(Claude) unverified`
   - §1: weight rule of the proportional model (c): given a link, $w_{ij}=s^{\mathrm{out}}_is^{\mathrm{in}}_j/(Wp_{ij})$ (eq. 4), so $\langle w_{ij}\rangle=s^{\mathrm{out}}_is^{\mathrm{in}}_j/W$ and the strengths are kept on average; applied to the World Trade Web (year 2000). The paper calls the method the fitness-induced configuration model (FiCM), not a gravity model. `(Claude) verified: full text (arXiv v2)`
6. Tacchella, Cristelli, Caldarelli, Gabrielli & Pietronero (2012). A new metrics for countries' fitness and products' complexity. *Sci. Rep.* 2, 723. [doi](https://doi.org/10.1038/srep00723) · 768 cit.
   - §6: nonlinear Fitness–Complexity metric, the alternative to [24]. `(Claude) verified: abstract`
   - §1: "Fitness" in economic complexity, a different concept. `(Claude) verified: abstract`
7. Squartini, de Mol, den Hollander & Garlaschelli (2015). Breaking of ensemble equivalence in networks. *Phys. Rev. Lett.* 115, 268701. [doi](https://doi.org/10.1103/PhysRevLett.115.268701) · [arXiv](https://arxiv.org/abs/1501.00388) · 111 cit.
   - §2: with a degree sequence as constraint, microcanonical (exact) and canonical (on average) ensembles are not equivalent. `(Claude) verified: abstract`
8. Fosdick, Larremore, Nishimura & Ugander (2018). Configuring random graph models with fixed degree sequences. *SIAM Review* 60(2), 315–355. [doi](https://doi.org/10.1137/16M1087175) · [arXiv](https://arxiv.org/abs/1608.00607) · 353 cit.
   - §2: a configuration model must specify its graph space; the labelling choice is inconsequential for simple graphs but matters for multigraphs and self-loops. `(Claude) verified: abstract`
9. Squartini, Fagiolo & Garlaschelli (2011). Randomizing world trade. I. A binary network analysis. *Phys. Rev. E* 84, 046117. [doi](https://doi.org/10.1103/PhysRevE.84.046117) · [arXiv](https://arxiv.org/abs/1103.1243) · 155 cit.
   - §3: all binary representations of world trade are explained by the degree sequence. `verified: abstract`
   - used UN Comtrade data to build weighted, directed network `verified: full text`
   - used maximum likelihood methods, not [26] `verified:full text`
10. Squartini, Fagiolo & Garlaschelli (2011). Randomizing world trade. II. A weighted network analysis. *Phys. Rev. E* 84, 046118. [doi](https://doi.org/10.1103/PhysRevE.84.046118) · [arXiv](https://arxiv.org/abs/1103.1249) · 139 cit.
    - §3, §5: weighted representations of world trade are not explained by the strength sequence. `verified: abstract / full text`
    - dis-assortativity and high clustering are examples of un-explained properties `verified: full text`
11. Mastrandrea, Squartini, Fagiolo & Garlaschelli (2014). Enhanced reconstruction of weighted networks from strengths and degrees. *New J. Phys.* 16, 043022. [doi](https://doi.org/10.1088/1367-2630/16/4/043022) · [arXiv](https://arxiv.org/abs/1307.2104)
    - §3, §5: strengths alone give poor results, strengths + degrees give accurate ones; the degrees are irreducible to the strengths. `verified: abstract`
    - "degrees are often more informative" `verified: abstract`
    - §3: "the WCM prefers those predicting much denser networks than the real ones". `verified: full text`
    - §3: "We assume that each $w_{ij}$ is a non-negative integer number"; mixed Bose–Fermi distribution, eq. (7). `verified: full text`
12. Mastrandrea, Squartini, Fagiolo & Garlaschelli (2014). Reconstructing the world trade multiplex: the role of intensive and extensive biases. *Phys. Rev. E* 90, 062804. [doi](https://doi.org/10.1103/PhysRevE.90.062804) · [arXiv](https://arxiv.org/abs/1402.4171) · 76 cit.
    - §3: a degree + strength model reproduces almost 100 commodity layers of world trade. `verified: abstract`
    - §6: multiplex. `verified: abstract`
    - uses "Enhanced Configuration Model" `verified: full text`
    - "real economic networks and multiplexes are topologically very different from configurations inferred only from node strengths": `verified: abstract`
13. Di Vece, Garlaschelli & Squartini (2023). Reconciling econometrics with continuous maximum-entropy network models. *Chaos, Solitons & Fractals* 166, 112958. [doi](https://doi.org/10.1016/j.chaos.2022.112958) · [arXiv](https://arxiv.org/abs/2210.01179) · 13 cit.
    - §3: continuous-weight models (integrated and conditional) tested on world trade. `verified: abstract`
    - §3: CReMA belongs to the "conditional" class. `verified: full text`
14. Di Vece, Pijpers & Garlaschelli (2024). Commodity-specific triads in the Dutch inter-industry production network. *Sci. Rep.* 14, 3625. [doi](https://doi.org/10.1038/s41598-024-53655-3) · [arXiv](https://arxiv.org/abs/2305.12179)
    - §3: maximum-entropy null models controlling for node heterogeneity and reciprocity, on 187 commodity layers. `verified: abstract`
    - §3: these include DBCM + CReMA. `verified: full text` (inferred from the authors' NuMeTriS package description, not from the paper)
    - §5: most single-commodity layers show no significant triadic motif, the aggregate network shows many. `verified: abstract`
15. Xu, Wang, Jawadi & Zhou (2023). Reconstruction of international energy trade networks with given marginal data: a comparative analysis. *Chaos, Solitons & Fractals* 167, 113031. [doi](https://doi.org/10.1016/j.chaos.2022.113031) · 17 cit.
    - §3, §5: seven reconstruction methods on 16 UN-Comtrade energy trade networks; fitness-based methods ("Cimi", "Musm") perform best. `verified: abstract`
    - not the NEMTropy package, but used a entropy-based methods
16. Squartini & Garlaschelli (2012). Triadic motifs and dyadic self-organization in the World Trade Network. *LNCS* 7166, 24–35. [doi](https://doi.org/10.1007/978-3-642-28583-7_3) · [arXiv](https://arxiv.org/abs/1201.1215) · 56 cit. (conference paper)
    - §5: triadic motifs in world trade are not explained by in- and out-degrees, but are once reciprocal links are fixed. `(Claude) verified: abstract`
17. Dueñas & Fagiolo (2013). Modeling the International-Trade Network: a gravity approach. *J. Econ. Interact. Coord.* 8(1), 155–178. [doi](https://doi.org/10.1007/s11403-013-0108-y) · [arXiv](https://arxiv.org/abs/1112.2867) · 139 cit.
    - §6: gravity reproduces the weighted network only if the observed links are fixed. `(Claude) verified: abstract`
18. Di Vece, Garlaschelli & Squartini (2022). Gravity models of networks: integrating maximum-entropy and econometric approaches. *Phys. Rev. Research* 4, 033105. [doi](https://doi.org/10.1103/PhysRevResearch.4.033105) · [arXiv](https://arxiv.org/abs/2107.02650) · 20 cit.
    - §6: maximum-entropy models with GDP and distance outperform the purely econometric gravity model on world trade. `(Claude) verified: abstract`
19. Almog, Squartini & Garlaschelli (2015). A GDP-driven model for the binary and weighted structure of the International Trade Network. *New J. Phys.* 17, 013009. [doi](https://doi.org/10.1088/1367-2630/17/1/013009)
    - §6: GDP-based null model (FIT in planning.md). `(Claude) unverified`
20. Serrano, Boguñá & Vespignani (2009). Extracting the multiscale backbone of complex weighted networks. *PNAS* 106(16), 6483–6488. [doi](https://doi.org/10.1073/pnas.0808904106) · [arXiv](https://arxiv.org/abs/0904.2389) · 1,095 cit.
    - §6: per-link null model (disparity filter); the directed case is in the Supporting Information. `(Claude) verified: full text`
21. Serrano, Boguñá & Vespignani (2007). Patterns of dominant flows in the world trade web. *J. Econ. Interact. Coord.* 2(2), 111–124. [doi](https://doi.org/10.1007/s11403-007-0026-y) · [arXiv](https://arxiv.org/abs/0704.1225) · 232 cit.
    - §6: the filter applied to world trade. `(Claude) verified: abstract`
22. Gemmetto & Garlaschelli (2015). Multiplexity versus correlation: the role of local constraints in real multiplexes. *Sci. Rep.* 5, 9120. [doi](https://doi.org/10.1038/srep09120) · [arXiv](https://arxiv.org/abs/1409.5253) · 44 cit.
    - §6: overlap between layers against degree- and strength-preserving null models, tested on the International Trade Network; plain correlations can mislead. `(Claude) verified: abstract`
23. Squartini, Caldarelli, Cimini, Gabrielli & Garlaschelli (2018). Reconstruction methods for networks: the case of economic and financial systems. *Physics Reports* 757, 1–47. [doi](https://doi.org/10.1016/j.physrep.2018.06.008) · [arXiv](https://arxiv.org/abs/1806.06941) · 143 cit.
    - §6: review of reconstruction methods, including the directed enhanced model and gravity-type models. `(Claude) verified: full text`
24. Hidalgo & Hausmann (2009). The building blocks of economic complexity. *PNAS* 106(26), 10570–10575. [doi](https://doi.org/10.1073/pnas.0900943106) · 4,500 cit.
    - §6: Economic Complexity Index. `(Claude) unverified`
25. Saracco, Di Clemente, Gabrielli & Squartini (2015). Randomizing bipartite networks: the case of the World Trade Web. *Sci. Rep.* 5, 10595. [doi](https://doi.org/10.1038/srep10595) · 228 cit.
    - §6: the bipartite configuration model reproduces the nestedness of the country–product matrix. `(Claude) verified: full text`
26. Squartini & Garlaschelli (2011). Analytical maximum-likelihood method to detect patterns in real networks. *New J. Phys.* 13, 083001. [doi](https://doi.org/10.1088/1367-2630/13/8/083001)
