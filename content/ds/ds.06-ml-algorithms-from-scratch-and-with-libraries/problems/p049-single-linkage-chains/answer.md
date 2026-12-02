## Model answer

**Single linkage** defines the distance between two clusters as the distance of their **closest pair** of points. Merging proceeds from the
smallest gaps upwards. Inside each blob the gaps are small, and along the bridge every gap is 1 unit, so the bridge points are absorbed one by
one and the two blobs become connected by a chain of 1-unit steps long before anything merges across a larger gap. The final merge then
joins the largest remaining gap, typically one far-away outlier or a corner of a blob, so the "2 clusters" are likely *both blobs plus the
bridge* against *one stray point*. One thin chain is enough to fuse two groups: this is called **chaining**.

**Average linkage** uses the mean distance over **all** pairs of points of the two clusters. The 100 + 100 points of the blobs are on average
about 10 units apart; a handful of bridge points barely changes that mean, so the blobs stay separate until the very last merge, and the bridge
points are shared out to whichever blob they are nearer.

On the **two moons**, chaining is exactly what is needed: each moon is a curved chain of close points, and the two moons are separated by a
gap larger than any step within a moon. Single linkage follows each curve and scores 1.0, while average and Ward, which prefer compact, round
groups, cut across the curves (0.33 and 0.24), like k-means.

Lesson: a linkage encodes a belief about what a cluster is (connected chain vs compact group). Choose it from the meaning of the data, and
check the result, rather than assuming one is best.

**Checklist: your answer should mention**
- [ ] ★ single linkage = distance of the closest pair of points
- [ ] ★ the bridge creates a chain of small gaps that fuses the blobs (chaining)
- [ ] the second "cluster" is then likely an outlier or a fragment
- [ ] average linkage = mean over all pairs, barely moved by a few bridge points
- [ ] the moons: chaining follows the curves (1.0); average and Ward prefer compact groups
- [ ] each linkage encodes a belief about clusters; choose from meaning and check

**Rate yourself:** 3 = every point · 2 = every ★ point and most of the rest · 1 = a ★ point missing
