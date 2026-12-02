## Walk-through

| point | within 1.1 | kind |
|---|---|---|
| 0 | 0, 1 → 2 | border (1 is core) |
| 1 | 0, 1, 2 → 3 | core |
| 2 | 1, 2, 3 → 3 | core |
| 3 | 2, 3 → 2 | border (2 is core) |
| 6 | 6, 7 → 2 | noise |
| 7 | 6, 7 → 2 | noise |
| 10 | 10, 11 → 2 | border (11 is core) |
| 11 | 10, 11, 12 → 3 | core |
| 12 | 11, 12 → 2 | border |

Cluster 0 grows from point 1 (reaches 0, 2, then 3 via core 2); cluster 1 grows from point 11.

## The lesson

Density is about **count within a radius**, not closeness alone: a pair of close points is not dense enough when `min_samples = 3`.
`min_samples = 2` would make 6 and 7 core points and a cluster of their own. A larger `eps` would have to reach 3 (from 6 to the point at 3), and then 7 also reaches 10, so all nine points would chain into one single cluster.
