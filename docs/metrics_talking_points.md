# Talking Points: Metrics (Louise)

Follow-up from the professor's check-up: review of our current metrics in `planning.md`, integration of the newly suggested metrics (**Theil index**, **unweighted & weighted directed nestedness**), mathematical definitions, and a consolidated list stating **why** we use each metric and **where it comes from**.

---

## 1. New Metrics Suggested by the Professor

### A. Concentration & Dependency: HHI + Theil Index
- **HHI ($Y_2$) & $N^{\mathrm{eff}}$** (Barthélemy et al., 2005 — already in `planning.md`, proposed by Joscha): Standard baseline for trade concentration (confirmed as reasonable at the check-up). For importer $j$ with supplier shares $\pi_{ij} = w_{ij} / s_j^{\mathrm{in}}$:

  $$
  \mathrm{HHI}_j = Y_2^{\mathrm{in}}(j) = \sum_i \pi_{ij}^2 \in \left[\frac{1}{k_j^{\mathrm{in}}},\, 1\right], \qquad N_j^{\mathrm{eff}} = \frac{1}{\mathrm{HHI}_j}.
  $$

- **Theil Index (Theil, 1967 — suggested at check-up):** Entropy-based concentration/inequality measure. For $N$ active countries with trade values $x_i$ and mean $\bar{x} = \frac{1}{N}\sum_{i=1}^N x_i$ (equivalently, shares $p_i = x_i / \sum_k x_k$):

  $$
  T = \frac{1}{N}\sum_{i=1}^{N} \frac{x_i}{\bar{x}} \ln\!\left(\frac{x_i}{\bar{x}}\right) = \ln N + \sum_{i=1}^{N} p_i \ln p_i \in [0, \ln N], \qquad T_{\mathrm{norm}} = \frac{T}{\ln N} \in [0, 1].
  $$

  - *Why we use it:* Unlike HHI (dominated by the top 1–2 actors), Theil captures inequality across the full distribution, **scales cleanly regardless of node count $N$** (crucial when comparing sparse upstream layers like gallium/arsenic against all goods), and is **additively decomposable** into *within-group* and *between-group* inequality (e.g. regions or supply-chain tiers).
  - *Team decision:* Compute Theil at the **network level** (global export concentration across countries, decomposable by region) or at the **node level** (each importer's supplier diversity alongside HHI)?

### B. Weighted & Unweighted Nestedness — *Standalone Section* (Mariani et al., *Physics Reports*, 2019; `arXiv:1905.07593`)
- **Decision from Prof check-up:** Do **not** compute WNODF alone. Compute and compare **three** nestedness measures across all layers and supply-chain tiers:
  1. **Unweighted (binary) NODF:** Captures nestedness of the binary trade topology (partner overlap).
  2. **Weighted NODF (WNODF):** Captures nestedness when trade values must also decrease along the hierarchy.
  3. **Spectral nestedness:** Based on the leading eigenvalue $\lambda_1$ of the adjacency/weight matrix (Mariani et al., 2019).
- **Comparative check:** Validate all three via z-scores against **DBCM** (for binary NODF) and **CReMA** (for WNODF & spectral), and explicitly contrast them (e.g., comparing/subtracting z-scores across NODF, WNODF, and spectral nestedness) to separate binary vs. weight-driven hierarchy and guard against metric-specific artifacts:

  $$
  z_{\mathcal{N}} = \frac{\mathcal{N}_{\mathrm{obs}} - \langle \mathcal{N} \rangle_{\mathrm{NM}}}{\sigma_{\mathcal{N},\,\mathrm{NM}}}.
  $$

- **Link to Lecture 3:** Explains *why* centrality rankings (strength, PageRank, betweenness) align or diverge across layers and supply-chain tiers (upstream raw materials vs. downstream manufacturing).

---

## 2. Consolidated Master List of Metrics (Why & Where They Come From)

| Category | Metric | Why We Use It | Origin / Source | Status |
|---|---|---|---|---|
| **Global Structure** | Strength distribution, weighted reciprocity, weighted clustering, strength assortativity | Characterize heterogeneity, one-way vs. mutual trade, regional triangles, and whether big traders connect to big or small partners (validated against null models). | **Course (Lectures 2 & 6)** + weighted/directed extensions (Squartini et al., 2013; Barrat et al.) | Done |
| **Global Structure** | Bow-Tie decomposition (with value shares) | Separate pure suppliers (`IN`), core trading hubs (`SCC`), and pure consumers (`OUT`) in directed trade flows. | **Course (Lecture 3)**; Broder et al. (2000); Vitali et al. (2011) | Done |
| **Nestedness *(standalone)*** | **Unweighted NODF, WNODF & spectral nestedness** (vs. null models) | Measure core-periphery hierarchy, separate binary vs. weight-driven structure, and explain why centrality rankings align or diverge across layers. | **Prof check-up** + **Course (Lecture 3)**; Mariani et al. (*Physics Reports*, 2019), `arXiv:1905.07593` | **To add** |
| **Concentration** | Export & import HHI ($Y_2$), effective partners ($N^{\mathrm{eff}}$) | Quantify how dependent each country is on a handful of suppliers/buyers (redundancy). | Barthélemy et al. (2005) — confirmed at **Prof check-up** | Done |
| **Concentration** | **Theil index** ($T$, $T_{\mathrm{norm}}$) | Complement HHI across the full distribution, compare layers with different $N$, and decompose concentration into *within-group* vs. *between-group* inequality. | **Prof check-up**; Theil (1967) | **To add** |
| **Node Importance** | In/out-strength, PageRank, CheiRank, weighted betweenness ($d=1/w$), Spearman/Kendall rank comparison | Distinguish raw trade volume from structural brokerage and recursive partner importance; spot "hidden bridges" where rankings disagree. | **Course (Lecture 3)**; Opsahl et al. (2010); Ermann & Shepelyansky (2011) | Done |
| **Communities** | Directed weighted Louvain ($Q_d$ vs. null), NMI (vs. regions & all-goods) | Detect trading blocs beyond chance and test whether they are driven by geography or industry-specific geopolitics. | **Course (Lecture 5)**; Leicht & Newman (2008); Dugué & Perez (2022) | To do |
| **Robustness** | Retained supply ($\Psi$), weighted global efficiency ($E$), importers losing $>50\%$ supply, single-exporter & importer removal | Measure how fast trade volume and connectivity collapse under targeted vs. random removals, separating pure sources from structural connectors. | **Course (Lecture 7)**; Latora & Marchiori (2001); Dall'Asta et al. (2006) | Done |

---

## 3. Decisions Locked In at the Check-Up

1. **Nestedness protocol:** Compute **unweighted NODF + WNODF + spectral nestedness**, compare/contrast them against DBCM/CReMA null models, and dedicate a standalone section to nestedness.
2. **Supply-chain tiers scope:** Run the **full metric suite** across all upstream/downstream sub-layers (crude oil $\to$ refined $\to$ plastics; gallium/arsenic/molybdenum $\to$ semiconductors), then curate and highlight only the most striking contrasts in the final report.
3. **SIPRI / TIV comparability:** Rely on scale-invariant metrics (HHI, Theil, NODF/WNODF/spectral nestedness, PageRank) and z-scores against each layer's own DBCM/CReMA null model so BACI (USD) and SIPRI (TIV) remain directly comparable.