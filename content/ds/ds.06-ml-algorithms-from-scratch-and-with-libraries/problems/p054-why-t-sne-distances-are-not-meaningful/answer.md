## Model answer

t-SNE turns high-dimensional data into a 2-D picture in three steps, and each step throws away a kind of distance information.

1. **Neighbour probabilities in the original space.** Around every point a Gaussian assigns each other point a probability of being its
   neighbour. The width of that Gaussian is chosen **separately for each point** so that every point has about the same effective number of
   neighbours, the perplexity. A point in a dense cluster gets a narrow Gaussian, a point in a sparse cluster a wide one. So a tight cluster
   and a loose cluster look alike: **sizes and densities are erased**.
2. **Heavy-tailed similarities in 2-D.** In the picture, similarities use a Student-t distribution, which lets moderately distant points sit
   much further apart. This removes crowding, but **gaps between clusters are exaggerated by an arbitrary amount**.
3. **The objective.** t-SNE minimises a KL divergence that strongly punishes putting true neighbours far apart but hardly cares at which
   distance far-apart points end up. **Global distances are not optimised at all.** The problem is non-convex and starts from a random (or PCA)
   layout, so different runs give different global arrangements.

The experiment shows the result. B is six times as wide as A in reality; t-SNE draws it only 1.2 to 2.7 times as wide. The A−B gap is a tenth of
the A−C gap; t-SNE shows anything from 0.06 to 0.67 depending only on the perplexity. One setting (perplexity 100, 0.06) happens to land closest, but
with real data you never know the truth, so nothing tells you which setting to believe. PCA, a linear map, kept the ratio (0.10).

What t-SNE **does** keep is neighbourhoods: its trustworthiness was 0.911 against PCA's 0.839, while the rank correlation of all pairwise
distances was worse (0.780 against 0.974). It is a tool for local structure.

**UMAP** builds a nearest-neighbour graph and lays it out in 2-D; `n_neighbors` plays the role of perplexity and `min_dist` controls packing. It
is faster and often keeps somewhat more global structure, but the same rules apply: neighbourhoods mean something, sizes and distances do not.

Rules for reading a plot: you may read "these points are neighbours" and "this group is separate" if it holds across **several seeds and
perplexities**; you may not read cluster sizes, gaps, densities or axes. Compare with a shuffled version of the data, since noise can show
"clusters" at low perplexity. Never cluster on t-SNE coordinates or feed them to a model: cluster in the original space and use t-SNE only to look.

**Checklist: your answer should mention**
- [ ] ★ perplexity erases sizes, Student-t exaggerates gaps, the KL objective ignores far distances
- [ ] non-convex, random start: layouts change between runs
- [ ] the size ratio 6 shown as 1.2 to 2.7, the gap ratio 0.10 shown as 0.06 to 0.67
- [ ] "one perplexity was close" does not help when the truth is unknown
- [ ] what is preserved: neighbourhoods (trustworthiness 0.911 vs 0.839)
- [ ] UMAP: same limits; `n_neighbors` plays the role of perplexity
- [ ] ★ rules: read neighbours only, try several seeds and perplexities, never cluster on the output

**Rate yourself:** 3 = every point · 2 = every ★ point and most of the rest · 1 = a ★ point missing
