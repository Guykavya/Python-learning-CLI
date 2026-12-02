# Problem plan: dsa.13 Greedy algorithms (35 problems)

Rules and format: see [dsa.07-problem-plan.md](dsa.07-problem-plan.md). Function style (`from solution import f`).
Ids `dsa.13.p001`…`p035`, folder `pNNN-slug`. **Order follows the chapter** (`Ch.` = chapter section).
**Mix:** 13 drill, 12 applied, 8 deep, 2 challenge. Kinds: 30 code, 3 trace, 2 explain.
**assessment:** explain = p001, trace = p003, fix = p018, build = p035.

**Greedy tests:** whenever a problem has a brute force (subsets, permutations, DP, BFS), the test compares the
learner's answer with it on many small seeded random inputs (`random.Random(seed)`), plus fixed edge cases.
"Find the counterexample" problems (p004, p015) run the learner's input through the wrong greedy and through
an optimal solver inside the test and check that they differ. Explain problems are self-rated against `answer.md`
(a checklist of the points a good answer makes), not graded by a test.

**Pinned rules (from the chapter, so tests and chapter agree):**
- Intervals are `(start, end)` pairs with `start <= end`, given as lists or tuples, unsorted unless stated.
- Activity selection, meeting rooms I, non-overlapping intervals: **touching intervals do not overlap** (`end == next start` is fine).
- Merge intervals: **touching intervals merge** (`[1,3]` and `[3,5]` become `[1,5]`).
- Arrows (balloons are closed intervals): touching balloons **share** one arrow.
- Platforms / rooms: use the chapter's rule in Ch. 6 for an arrival at the same time as a departure; state it in `problem.md`.
- Huffman (p031, p032): use the chapter's `heapq` implementation and tie-break from Ch. 13 exactly.

## A. What makes a greedy choice safe (Ch. 2–4)

| # | Title | Tier | Kind | Idea / tests | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 1 | What is an exchange argument? | drill | explain | `assessment = "explain"`; explain it for activity selection; checklist: optimal solution O, swap its first choice for greedy's, "no worse", repeat on the rest | answer.md gives marking points, but add two weak-answer examples (true but vague) so self-grading has a clear bar. | Free-text answer; accept a swap argument, a staying-ahead argument or a picture; optional: write the exchange for activity selection. |
| 2 | Activity selection | drill | code | earliest finish; return the count; touching OK; vs brute force over subsets (n ≤ 10) | Sound (7 named tests, messages present); consider one more hand-built edge case such as duplicates or an empty input if not already named. | Sort by end time (the chapter way); sorting by start with a replace rule can also pass; tests compare size and validity. |
| 3 | Trace activity selection | drill | trace | `assessment = "trace"`; `⚠ HAND-TRACE` 8 intervals: sorted order, then for each step chosen/skipped and the last finish time | expected.txt matches a real run (checked); add a line-by-line mark scheme so a learner can see which printed line first went wrong. | Learner can trace by hand or by running with print; optional: a second input to retrace without the code, and an off-by-one variant of the program to spot. |
| 4 | Wrong greedy rules for scheduling | applied | code | return one input where "earliest start" fails and one where "shortest first" fails; test checks each with brute force | solution.md states no O(...) complexity; add time and space plus a line on the slower approach. | Learners can find the counterexample by hand or by brute force; optional: add a fourth rule to refute. |

## B. Interval variants (Ch. 5–6)

| # | Title | Tier | Kind | Idea / tests | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 5 | Non-overlapping intervals | applied | code | minimum removals; vs brute force | Sound (6 named tests, messages present); consider one more hand-built edge case such as duplicates or an empty input if not already named. | Sort by end and count, or DP (slower); optional: return which intervals to remove. |
| 6 | Minimum arrows to burst balloons | applied | code | closed intervals; vs brute force | Sound (6 named tests, messages present); consider one more hand-built edge case such as duplicates or an empty input if not already named. | Sort by end or sort by start and shrink the window; same answer. |
| 7 | Merge intervals | drill | code | touching merge; unsorted input; one interval; empty list | Sound (7 named tests, messages present); consider one more hand-built edge case such as duplicates or an empty input if not already named. | Sort by start then sweep, or sweep events; input untouched is checked; optional: in-place merge. |
| 8 | Insert interval | applied | code | sorted, non-overlapping input; new one before, after, inside, covering all | Sound (6 named tests, messages present); consider one more hand-built edge case such as duplicates or an empty input if not already named. | Linear three-phase scan or append and merge (O(n log n)); both pass; optional: binary search to find the spot. |
| 9 | Meeting rooms I | drill | code | can one person attend all; touching OK | Sound (7 named tests, messages present); consider one more hand-built edge case such as duplicates or an empty input if not already named. | Sort and compare neighbours, or all pairs on tiny input; optional: return the clashing pair. |
| 10 | Assign meetings to rooms | applied | code | return a room number for each meeting (in input order); test checks no clash in a room and room count = max depth (vs brute force count) | Sound (7 named tests, messages present); consider one more hand-built edge case such as duplicates or an empty input if not already named. | Heap of free rooms or scan all rooms (slower); tests pin room numbers by a stated rule. |
| 11 | Platforms needed | applied | code | two sorted arrays sweep; chapter's same-time rule; vs O(n²) count | Sound (7 named tests, messages present); consider one more hand-built edge case such as duplicates or an empty input if not already named. | Sorted arrivals and departures with two pointers, or event sweep; optional: heap solution as in meeting rooms. |

## C. Knapsack and coins (Ch. 7–9)

| # | Title | Tier | Kind | Idea / tests | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 12 | Fractional knapsack | drill | code | sort by value/weight; float compare with `math.isclose`; capacity 0; zero-value items | Sound (6 named tests, messages present); consider one more hand-built edge case such as duplicates or an empty input if not already named. | Sort by ratio; a heap also works; optional: return the chosen fractions as well as the value. |
| 13 | Why 0/1 knapsack breaks greedy | drill | explain | self-rated; model answer gives a concrete instance and why the exchange argument breaks | answer.md gives marking points, but add two weak-answer examples (true but vague) so self-grading has a clear bar. | Free-text answer; counterexample by hand, by table, or by a script; optional: find the smallest failing instance. |
| 14 | Make change with the fewest coins (US coins) | drill | code | `[25,10,5,1]`; amounts 0..200 vs DP | Deterministic tests only (4 named); add a small randomised check against a brute force to catch off-by-one paths. | Division loop or per-coin while loop; optional: coins argument instead of fixed US list. |
| 15 | When greedy change fails | drill | code | return an amount where greedy ≠ optimal for `[1,3,4]`; test checks with DP | Deterministic tests only (4 named); add a small randomised check against a brute force to catch off-by-one paths. | Brute force or DP to find a better answer; tests check validity and optimality, so any method works. |
| 16 | Is this coin system canonical? | deep | code | check up to the chapter's bound; `[1,5,10]` true, `[1,3,4]` false; vs full DP check | Good coverage (random vs reference plus a subprocess time cap); the wall-clock cap is machine-dependent, so also assert an operation count or a clear n where O(n^2) cannot pass. | Pearson-bound check, or brute force up to a bound; the bound test decides, so both pass if correct. |

## D. Scheduling (Ch. 10)

| # | Title | Tier | Kind | Idea / tests | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 17 | Minimum waiting time | drill | code | shortest first; vs permutations (n ≤ 7) | Sound (6 named tests, messages present); consider one more hand-built edge case such as duplicates or an empty input if not already named. | Sort ascending and sum prefix waits, or a formula with weights; optional: weighted variant. |
| 18 | Fix the shortest-job-first scheduler | applied | code | `assessment = "fix"`; given code sorts jobs but never accumulates the wait time (and one more small bug); starter fails, fixed passes | Sound (6 named tests, messages present); consider one more hand-built edge case such as duplicates or an empty input if not already named. | Patch the one line or rewrite; optional: a second variant where the bug is in the tie rule. |
| 19 | Job sequencing with deadlines | applied | code | max profit, unit-time jobs; heap or slots; vs brute force | Sound (9 named tests, messages present); consider one more hand-built edge case such as duplicates or an empty input if not already named. | Sort by profit with slot array, or DSU for free slots (faster); optional: DSU version. |
| 20 | Minimise maximum lateness | deep | code | earliest deadline first; vs permutations | Sound (8 named tests, messages present); consider one more hand-built edge case such as duplicates or an empty input if not already named. | Earliest deadline first; tests check the lateness and the order is validated by lateness, so ties give several valid orders. |

## E. Greedy on arrays (Ch. 11)

| # | Title | Tier | Kind | Idea / tests | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 21 | Assign cookies | drill | code | sort both; vs brute force matching | Sound (8 named tests, messages present); consider one more hand-built edge case such as duplicates or an empty input if not already named. | Two sorted pointers or a heap; optional: each child may take two cookies. |
| 22 | Jump game | drill | code | furthest reach; zeros; one element | Good coverage (random vs reference plus a subprocess time cap); the wall-clock cap is machine-dependent, so also assert an operation count or a clear n where O(n^2) cannot pass. | Furthest reach scan, or backwards from the goal, or DP (slow); the time test pushes to the scan. |
| 23 | Jump game II | applied | code | minimum jumps; vs BFS | Good coverage (random vs reference plus a subprocess time cap); the wall-clock cap is machine-dependent, so also assert an operation count or a clear n where O(n^2) cannot pass. | Window BFS-by-levels greedy or DP (slow on the big input). |
| 24 | Gas station | applied | code | unique start or `-1`; vs brute force | Good coverage (random vs reference plus a subprocess time cap); the wall-clock cap is machine-dependent, so also assert an operation count or a clear n where O(n^2) cannot pass. | Single pass with a reset, or try every start (slow); optional: return all valid starts. |
| 25 | Best time to buy and sell stock II | drill | code | sum of rises; vs DP | Sound (5 named tests, messages present); consider one more hand-built edge case such as duplicates or an empty input if not already named. | Sum of rises, or valley-peak pairs; optional: at most k trades variant. |
| 26 | Candy distribution | deep | code | two passes; vs brute force (small n, small values); hints teach the two passes (not in the chapter) | Sound (6 named tests, messages present); consider one more hand-built edge case such as duplicates or an empty input if not already named. | Two passes, or one pass with slopes (harder); optional: circular arrangement. |
| 27 | Partition labels | applied | code | last occurrence; hints teach it (not in the chapter) | Sound (7 named tests, messages present); consider one more hand-built edge case such as duplicates or an empty input if not already named. | Last-occurrence scan or interval merging; both give the same sizes. |

## F. Numbers and strings (Ch. 12)

| # | Title | Tier | Kind | Idea / tests | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 28 | Largest number from an array | deep | code | compare `a+b` vs `b+a`; all zeros gives `"0"`; vs permutations | Sound (7 named tests, messages present); consider one more hand-built edge case such as duplicates or an empty input if not already named. | Comparator via cmp_to_key or string-repeat key; tests show the zeros and prefix traps. |
| 29 | Remove k digits | deep | code | smallest result; no leading zeros; empty gives `"0"`; vs brute force | Good coverage (random vs reference plus a subprocess time cap); the wall-clock cap is machine-dependent, so also assert an operation count or a clear n where O(n^2) cannot pass. | Monotonic stack, or repeated removal of the first peak (slow); optional: remove to make the largest. |
| 30 | Queue reconstruction by height | deep | code | tallest first, insert at k; vs permutations check; hints teach it | Sound (6 named tests, messages present); consider one more hand-built edge case such as duplicates or an empty input if not already named. | Sort then insert at index, or place into free slots; optional: verify the output as a checker. |

## G. Huffman (Ch. 13)

| # | Title | Tier | Kind | Idea / tests | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 31 | Trace Huffman coding | applied | trace | `⚠ HAND-TRACE` heap merges in order and the final code table for given frequencies, using the chapter's code and tie-break | expected.txt matches a real run (checked); add a line-by-line mark scheme so a learner can see which printed line first went wrong. | Learner can trace by hand or by running with print; optional: a second input to retrace without the code, and an off-by-one variant of the program to spot. |
| 32 | Huffman code lengths | deep | code | total bits (tie-independent); one symbol; vs reference and a brute-force optimal tree for ≤ 6 symbols | Good coverage (random vs reference plus a subprocess time cap); the wall-clock cap is machine-dependent, so also assert an operation count or a clear n where O(n^2) cannot pass. | Heap merge with counting depths; any tie-breaking gives the same total, but lengths per letter may differ, so tests should check total cost. |

## H. Harder problems and checking greedy (Ch. 14–16)

| # | Title | Tier | Kind | Idea / tests | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 33 | Task scheduler (greedy count) | challenge | code | formula vs simulation; hints teach the formula | Sound (7 named tests, messages present); consider one more hand-built edge case such as duplicates or an empty input if not already named. | Heap plus cooldown queue, or the closed-form formula; tests with exact list equality would reject other valid schedules. |
| 34 | Minimum cost to connect sticks | challenge | trace | `⚠ HAND-TRACE` given code: merges and total cost for `[2,4,3,6]` smallest-first, then the same with largest-first, ending with both totals | expected.txt matches a real run (checked); add a line-by-line mark scheme so a learner can see which printed line first went wrong. | Learner can trace by hand or by running with print; optional: a second input to retrace without the code, and an off-by-one variant of the program to spot. |
| 35 | Build a greedy checker | deep | code | `assessment = "build"`; `first_counterexample(greedy, brute, instances)` returns the first instance where they differ, else `None`; plus a random-instance stress helper (Ch. 15); tests use 3 problems, one where greedy is correct | solution.md states no O(...) complexity; add time and space plus a line on the slower approach. | Brute force over subsets or permutations, DP, or a stated reference; optional: add a random-instance generator. |

## Real-site problems (`external.toml`)

Already used in earlier modules, so **not** repeated here: merge-intervals, insert-interval, non-overlapping-intervals,
minimum-number-of-arrows-to-burst-balloons, largest-number, meeting-rooms(-ii) (Premium), task-scheduler, remove-k-digits;
CSES 1629, 1630, 1076.
Use (free LeetCode): assign-cookies, jump-game, jump-game-ii, gas-station, best-time-to-buy-and-sell-stock-ii, candy,
partition-labels, queue-reconstruction-by-height, lemonade-change, maximum-units-on-a-truck, boats-to-save-people,
two-city-scheduling, hand-of-straights, valid-parenthesis-string, wiggle-subsequence. CSES (ids from memory, unverified):
1074 Stick Lengths, 1090 Ferris Wheel, 1631 Reading Books, 1632 Movie Festival II.

## Module summary
- This module is the most consistent: no messageless asserts anywhere, all code problems have hints (3 each), and random-vs-brute-force checks are common.
- p004 and p035 have no complexity line in solution.md; add it first.
- Traces p003, p031 and p034 match a real run; p031 and p034 are long statements with no mark scheme.
- Exact-list comparisons (p007, p008, p009, p010, p012, p018, p022-p024, p029, p030) may reject another valid answer; verify the statement fixes the output (merge order, room numbers, tie order).
- Explain problems p001 and p013 are fine; add a stretch variant (write the exchange argument) for the strong learner.
