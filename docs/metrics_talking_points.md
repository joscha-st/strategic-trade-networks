# Talking Points: Metrics (Louise)

Follow-up from the professor's check-up: review of our current metrics in `planning.md`, integration of the newly suggested metrics (**Theil index**, **weighted directed nestedness**), mathematical definitions, and a consolidated list stating **why** we use each metric and **where it comes from**.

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
  - *Discussion point:* Compute Theil at the **network level** (global export concentration across countries, decomposable by region) or at the **node level** (each importer's supplier diversity alongside HHI)?

### B. Weighted Directed Nestedness — *Standalone Section* (Mariani et al., *Physics Reports*, 2019; `arXiv:1905.07593`)
- **Origin:** Flagged by the professor as a **major standalone topic worth its own section**; directly connects to **Lecture 3** (in perfectly nested networks, all centrality measures induce the exact same node ranking).
- **Why we use it:** Tests whether specialist countries (low strength) only trade with generalist hubs (high strength), forming a strict core-periphery hierarchy rather than separate regional blocs. It directly explains *why* our centrality rankings (strength vs. PageRank vs. betweenness) align or diverge across layers.
- **Weighted formulation & null-model validation:** Following Mariani et al. (2019), we can use **WNODF** (Weighted Nestedness metric based on Overlap and Decreasing Fill) or **spectral nestedness** (largest eigenvalue $\rho(W)$ of the weight matrix), and **must** validate against our weighted directed null models via z-score:

$$
z_{\mathcal{N}} = \frac{\mathcal{N}_{\mathrm{obs}} - \langle \mathcal{N} \rangle_{\mathrm{NM}}}{\sigma_{\mathcal{N},\,\mathrm{NM}}}.
$$

- *Discussion point:* Comparing nestedness across **supply-chain tiers** (crude oil $\to$ refined products $\to$ plastics; gallium/arsenic/molybdenum $\to$ semiconductors; defense) lets us test whether upstream raw materials are more strictly nested/hierarchical than downstream manufacturing.

---

## 2. Consolidated Master List of Metrics (Why & Where They Come From)

| Category | Metric | Why We Use It | Origin / Source | Status |
|---|---|---|---|---|
| **Global Structure** | Strength distribution, weighted reciprocity, weighted clustering, strength assortativity | Characterize heterogeneity, one-way vs. mutual trade, regional triangles, and whether big traders connect to big or small partners (validated against null models). | **Course (Lectures 2 & 6)** + weighted/directed extensions (Squartini et al., 2013; Barrat et al.) | Done |
| **Global Structure** | Bow-Tie decomposition (with value shares) | Separate pure suppliers (`IN`), core trading hubs (`SCC`), and pure consumers (`OUT`) in directed trade flows. | **Course (Lecture 3)**; Broder et al. (2000); Vitali et al. (2011) | Done |
| **Nestedness *(standalone)*** | **Weighted directed nestedness** (WNODF / spectral, vs. null model) | Measure core-periphery hierarchy and explain why different centrality rankings align or diverge across layers and supply-chain tiers. | **Prof check-up** + **Course (Lecture 3)**; Mariani et al. (*Physics Reports*, 2019), `arXiv:1905.07593` | **To add** |
| **Concentration** | Export & import HHI ($Y_2$), effective partners ($N^{\mathrm{eff}}$) | Quantify how dependent each country is on a handful of suppliers/buyers (redundancy). | Barthélemy et al. (2005) — to be validated at **Prof check-up** | Done |
| **Concentration** | **Theil index** ($T$, $T_{\mathrm{norm}}$) | Complement HHI across the full distribution, compare layers with different $N$, and decompose concentration into *within-group* vs. *between-group* inequality. | **Prof check-up**; Theil (1967) | **To add** |
| **Node Importance** | In/out-strength, PageRank, CheiRank, weighted betweenness ($d=1/w$), Spearman/Kendall rank comparison | Distinguish raw trade volume from structural brokerage and recursive partner importance; spot "hidden bridges" where rankings disagree. | **Course (Lecture 3)**; Opsahl et al. (2010); Ermann & Shepelyansky (2011) | Done |
| **Communities** | Directed weighted Louvain ($Q_d$ vs. null), NMI (vs. regions & all-goods) | Detect trading blocs beyond chance and test whether they are driven by geography or industry-specific geopolitics. | **Course (Lecture 5)**; Leicht & Newman (2008); Dugué & Perez (2022) | To do |
| **Robustness** | Retained supply ($\Psi$), weighted global efficiency ($E$), importers losing $>50\%$ supply, single-exporter & importer removal | Measure how fast trade volume and connectivity collapse under targeted vs. random removals, separating pure sources from structural connectors. | **Course (Lecture 7)**; Latora & Marchiori (2001); Dall'Asta et al. (2006) | Done |

---

## 3. Open Questions for the Team Meeting

1. **Trimming the list:** With Theil and a standalone Nestedness section added, should we drop secondary metrics in `planning.md` (e.g., Opsahl $\alpha$-blend, binary assortativity variants) to keep the report focused?
2. **Supply-chain hierarchy:** If we expand into upstream/downstream tiers (crude oil $\to$ refined $\to$ plastics; gallium/arsenic/molybdenum $\to$ semiconductors), do we run the full metric suite on every tier, or only the core ones (HHI, Theil, nestedness, $\Psi$)?
3. **SIPRI / TIV comparability:** Because SIPRI uses TIV (not USD), we should compare defense against BACI layers strictly via **scale-invariant metrics** (HHI, Theil, nestedness, PageRank, and z-scores against each layer's own null model) rather than raw weights.