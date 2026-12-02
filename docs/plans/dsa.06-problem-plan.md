# Problem plan and review: dsa.06 Binary search (40 problems)

Built 2026-12-01 from the problems that already exist (this module was written before plans were kept).
Columns **Quality** and **Flexibility** are the review input: what would make this problem teach better, and what
would let the learner solve it more than one way (extra accepted approaches, more test data shapes, optional variants).

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 1 | Classic binary search | drill | code | Classic binary search for distinct integers with a source scan banning bisect and index. | Add n = 1 and a query below and above all values as named cases. | Accept the closed or half-open template; stretch: count probes against the log2 bound. |
| 2 | Trace the probes of a closed binary search | drill | trace | Trace the probes of a closed binary search printing lo, mid, hi. | hints and mistakes rewritten 2026-12-01 | Give a second target to self-check. |
| 3 | Trace: closed against half-open | drill | trace | Trace closed against half-open search on the same list. | hints and mistakes rewritten 2026-12-01 | Self-check with a value that is present and one that is not. |
| 4 | Search insert position | drill | code | Search insert position (lower bound) with duplicates. | Add all-smaller and all-larger queries as named tests. | Accept half-open lower bound or closed with a result pointer; stretch: do it with bisect afterwards to compare. |
| 5 | Trace a half-open lower bound with duplicates | drill | trace | Trace a half-open lower bound with duplicates. | hints and mistakes rewritten 2026-12-01 | Self-check with a value that is missing. |
| 6 | Upper bound: how many are at most x | drill | code | Upper bound: count of elements <= x. | Add all equal elements and queries equal to the max. | Accept hi = mid half-open or the closed variant; stretch: derive it from lower_bound(x+1) for integers. |
| 7 | Count occurrences of x | drill | code | Count occurrences of x as upper minus lower bound. | Add a query absent from the list (0) and a single-value list. | Accept helper functions or one fused search; stretch: count in a range. |
| 8 | First and last position | drill | code | First and last position of x via two bounds; -1 -1 for missing. | Add the single occurrence (first = last) as a named case. | Accept two bounds or a bound plus a scan (slow; large test blocks it); stretch: print the range length too. |
| 9 | Trace the bisect module | drill | trace | Trace bisect_left, bisect_right and insort results. | hints and mistakes rewritten 2026-12-01 | Self-check with a different list. |
| 10 | Explain: why halving is so fast | drill | explain | Explain why halving is fast: log2(n) probes, doubling input adds one step. | Rubric with the 20 probes for a million and the sortedness requirement. | Optional: contrast with a linear scan cost table. |
| 11 | Floor and ceiling | drill | code | Floor and ceiling per query, printing none when absent. | Add the exact-hit case and a query between two elements. | Accept two bounds or bisect-style derivations; stretch: nearest value with ties. |
| 12 | Integer square root | drill | code | Integer square root as binary search on the answer. | Add n = 0, 1 and a very large n (10**18) in named tests. | Accept half-open or closed search; stretch: integer cube root, or compare with math.isqrt. |
| 13 | First bad version (interactive) | drill | code | Interactive first bad version with a limited number of questions. | Question counts are enforced; add a message that shows how many questions were used versus allowed. | Accept either template; stretch: also find the last good one. |
| 14 | Minimum in a rotated sorted array (interactive) | applied | code | Interactive minimum of a rotated sorted array with distinct values. | Add n = 1 and rotation by 0 (already sorted) as explicit tests. | Accept compare-with-last or compare-with-first; stretch: duplicates (p028). |
| 15 | Search in a rotated sorted array | applied | code | Search in a rotated sorted array by deciding which half is sorted. | Add a target equal to the pivot element and an absent one. | Accept find-the-pivot then plain search (two passes); stretch: duplicates. |
| 16 | Koko eating bananas | applied | code | Koko: binary search on speed with an hours-needed predicate. | Add piles with huge values and h equal to the number of piles (answer max). | Accept closed or half-open; stretch: prove the predicate is monotonic (p025). |
| 17 | Capacity to ship packages | applied | code | Capacity to ship: binary search between max weight and the sum. | Add days = 1 (answer the sum) and days = n (answer the max). | Accept either template; stretch: also print the schedule. |
| 18 | Trace the search for a ship capacity | applied | trace | Trace the search for a ship capacity printing each probe and days needed. | hints and mistakes rewritten 2026-12-01 | Self-check with another day count. |
| 19 | Minimum days to make bouquets | applied | code | Bouquets: smallest day with k adjacent flowers, impossible case printed. | Add the impossible case (m*k > n) as a named test. | Accept any template; stretch: also print which flowers form bouquets. |
| 20 | Aggressive cows | applied | code | Aggressive cows: maximise the minimum distance with a greedy feasibility check. | Add c = 2 and c = n explicitly; stalls given unsorted tested. | Accept binary search on distance; stretch: print the positions. |
| 21 | Search a 2D matrix | applied | code | Search a 2D matrix treating it as one sorted array with divmod. | Add a 1 x n and n x 1 shape; mention the other valid route (row then column). | Accept two searches or the flat index trick; stretch: matrix with sorted rows only. |
| 22 | Peak of a mountain (interactive) | applied | code | Interactive mountain peak with a query limit. | Add a peak at index 1 and at n - 2 explicitly. | Accept comparing a[mid] with a[mid+1]; stretch: allow plateaus. |
| 23 | Time-based key-value store | applied | code | Time-based key-value store: bisect over a per-key time list. | Add a get before the first set (empty result) and equal times. | Accept manual bisect (required); stretch: delete command. |
| 24 | Trace a search in a rotated array | applied | trace | Trace a search in a rotated array with sorted-half decisions. | hints and mistakes rewritten 2026-12-01 | Self-check with a target on the left part. |
| 25 | Explain: is this predicate monotonic? | applied | explain | Explain which predicates are monotonic for binary search on the answer. | Rubric with the counter-example for a non-monotonic predicate. | Allow extra predicates to analyse; stretch: write the code skeleton. |
| 26 | Factory machines | applied | code | Factory machines: binary search on time with the sum of t // k products. | Add a huge answer to hit big ints and a single machine. | Accept any template; stretch: print the per-machine product counts. |
| 27 | Split array largest sum | deep | code | Split array largest sum: binary search on the cost and a greedy piece count. | Add m = 1 (the sum) and m = n (the max) and zeros. | Accept this method (DP is slower and not intended); stretch: print the split. |
| 28 | Minimum in a rotated array with duplicates | deep | code | Rotated minimum with duplicates: shrink hi by one when equal. | Add an all-equal array and the near-all-equal one with a single drop. | Accept the shrink rule; stretch: explain the O(n) worst case (p040). |
| 29 | Search in an array of unknown size (interactive) | deep | code | Interactive search in an unknown-size array: doubling then bisect. | Add a test where the target is at index 0 and one beyond the largest probe. | Accept doubling or a fixed large guess if queries are allowed; stretch: count queries. |
| 30 | Fix the broken lower bound | deep | code | Fix the broken lower bound with named bug tests. | Ensure each bug has its own failing test; add the hi = n versus n - 1 case. | Accept any fixed version; stretch: also fix upper bound. |
| 31 | Kth smallest in a sorted matrix | deep | code | Kth smallest in a row and column sorted matrix: binary search on value with a counting staircase. | Add duplicates around the answer and k = n*n. | Accept the heap method for small n, large tests need the search; stretch: print the count function. |
| 32 | Trace the search for a mountain peak | deep | trace | Trace the search for a mountain peak with the a[mid] versus a[mid+1] rule. | hints and mistakes rewritten 2026-12-01 | Self-check with another peak. |
| 33 | Trace a doubling search | deep | trace | Trace a doubling (exponential) search followed by bisect. | hints and mistakes rewritten 2026-12-01 | Self-check with another target. |
| 34 | Explain: the three binary search templates | deep | explain | Explain the three binary search templates (closed, half-open, answer). | Rubric with which invariant each template keeps. | Optional: write all three for lower_bound. |
| 35 | Trace a loop that never ends | deep | trace | Trace a loop that never ends (lo = mid with floor mid). | hints and mistakes rewritten 2026-12-01 | Add a variant that uses the upper mid to see the fix. |
| 36 | Kth of two sorted arrays (interactive) | challenge | code | Interactive kth of two sorted arrays with a limited number of probes. | Add one empty-like side (n = 1) and k = 1 and k = n + m. | Accept the partition binary search; stretch: median. |
| 37 | Build a sorted multiset | challenge | code | Build a sorted multiset with bisect-style insert, remove and count commands. | Add removing a missing value and many duplicates. | Accept the manual bisect with list insert; stretch: kth smallest command. |
| 38 | Solve an equation by bisection | challenge | code | Solve x^3 + x = c by bisection on reals with 6 printed digits. | Add c = 0 and a value around 10**18 so a fixed 50 iterations fails. | Accept fixed iterations or an epsilon loop; stretch: Newton's method comparison. |
| 39 | Trace a bisection on real numbers | deep | trace | Trace a bisection on reals printing lo, hi and width. | hints and mistakes rewritten 2026-12-01 | Self-check with another function. |
| 40 | Explain: why duplicates break the rotated search | deep | explain | Explain why duplicates break the rotated search: worst case O(n) example arrays. | Rubric with the case a[mid] == a[lo] == a[hi]. | Optional: design the fallback. |

## Module summary

- Real defect: all ten trace problems (p002, p003, p005, p009, p018, p024, p032, p033, p035, p039) share byte-identical hints.md and mistakes.md that are not about the program; rewrite each.
- Explain problems (p010, p025, p034, p040) have no rubric for self-grading.
- Interactive problems (p013, p014, p022, p029, p036) should report the number of questions used versus allowed in failure messages.
- Boundary cases (n = 1, query below/above all values, answer at the ends) are the usual missing named tests.
- Fix first: the ten trace problems above, then p012 (large n) and p038 (iteration count).
