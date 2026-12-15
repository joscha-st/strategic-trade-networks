# Check-in: analysis outline and questions

Trade networks of strategic industries (BACI 2024): crude oil, semiconductors and defense, each compared with all goods as a baseline. All layers are directed and weighted (edge $i \to j$ = exports of $i$ to $j$, in thousand USD) and share one set of 226 country nodes. Details and formulas: `planning.md`.

## Analysis outline

### A. Global structure
How heterogeneous are the countries, does trade flow both ways, do big traders trade with big or small ones, do partners of partners trade, and which countries are sources, core and sinks?
- **Why weighted:** value share of the largest links; binary clustering and assortativity against the double-edge swap; binary degree attack against value attack.
- **Concentration:** in/out strength distributions; heavy-tailed rather than scale-free with about 200 nodes.
- **Reciprocity:** binary and weighted reciprocity (Squartini et al. 2013).
- **Assortativity:** strength assortativity and weighted average nearest-neighbour strength.
- **Clustering:** weighted clustering (Barrat et al. 2004).
- **Sources, core and sinks:** bow-tie decomposition with the share of trade value between the regions.
- Each measure is tested against null models (see the question below).
- Centrality: Nestedness of the networlk analsys


### B. Node importance
Which countries matter, and why? Size (strength), position (betweenness, PageRank) and exposure (import dependency) are separated, and the rankings are compared.
- **Size:** in/out strength; export and import concentration (HHI, effective number).
- **Intermediaries:** weighted directed betweenness with link length $1/w_{ij}$.
- **Importance through partners:** weighted PageRank (importers) and CheiRank (exporters); Spearman and Kendall against strength; rank-disagreement table (Week 3).
- **Import dependency:** HHI, effective number of suppliers and largest supplier share per importer.

### C. Communities
Do countries form trading blocs, and do the blocs follow geography or the structure of all trade?
- Louvain on directed weighted modularity, several seeds and resolutions, tested against a null ensemble.
- NMI between the partition and region labels, and between each strategic layer and all goods.
- Stability across seeds and weight transformations; comparison with label propagation (Week 5).

### D. Robustness
How much of the supply survives if exporters drop out, and which countries make importers vulnerable?
- **Random vs targeted removal** (Week 7): largest exporters first, against random failure.
- **Network outcomes:** supply still delivered to the remaining importers; weighted global efficiency (Latora and Marchiori 2001); share of importers losing more than half of their supply.
- **Key exporter:** random failure with and without the country whose loss hurts importers most.
- **Supplier or connector:** single-exporter removal, supply loss against connectivity loss among the others.
- **Scenarios:** e.g. Gulf exporters, Taiwan, East Asia, USA in defense; each compared with the same removal in all goods.
- **Demand side:** buyers dropping out.
- **Intermediaries:** indirect exposure through intermediaries (semiconductors only).
- First-order damage without rerouting.

### E. Synthesis and multiplex
Comparison of the layers as one multiplex network; planned after A to D.

## Question: null models for weighted, directed networks

The course null models (ER, double-edge swap, configuration model) are binary and mostly undirected. Our layers are directed, and link values span more than ten orders of magnitude. We currently use two null models:
- **N1:** link values reshuffled over the fixed links.
- **N2:** directed double-edge swap (keeps every in- and out-degree; Erdős et al. 2010), then values reshuffled.

Both keep the degrees and the value distribution but not the strengths (total exports and imports per country).

1. Is the directed swap with reshuffled values an acceptable null model for weighted measures (reciprocity, clustering, assortativity, import concentration), or do we need a model that also keeps the strengths, e.g. CReMA (Parisi et al. 2020, conditional on the directed binary configuration model)?
2. Weighted configuration models with integer weights (WRG, DWCM, DECM) depend on the unit (thousand USD). Is it fine to use only continuous-weight models such as CReMA for weighted questions?
3. The all-goods layer is so dense that the swap can rewire only about 6% of the links. How should a weighted, directed measure be tested on such a dense network?
4. How many samples per ensemble are expected (we use 20)?


--> for null models:
garla schelly, paper in nature physics 
and luciano pietronero
paper nestedness in complex networks by him 


HHI a goodm measure??


think again about what networks to analyze (e.g. rare earths before semiconductors)