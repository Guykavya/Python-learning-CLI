## Hint 1

Keep a dictionary of distances between **active** cluster ids, a dictionary of sizes, and the list of active ids. After a merge, which
distances must you add, and which clusters stop being active?

## Hint 2

```text
dist[(i, j)] = point distances, i < j; size[i] = 1; active = [0..n-1]
for new in n .. 2n-2:
    (a, b) = closest active pair, a < b; h = d(a, b)
    for every other active c: dist[(c, new)] = (size[a]*d(a,c) + size[b]*d(b,c)) / (size[a]+size[b])
    size[new] = size[a] + size[b]; rows.append([a, b, h, size[new]])
    active = active without a, b, plus new
cut: replay the first n-1-(k-1) merges, collecting the members of each id; label the remaining groups
```
