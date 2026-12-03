# Problem plan: dsa.07 Recursion and backtracking (45 problems)

Use with [docs/guides/free-tier-authoring.md](../guides/free-tier-authoring.md) and the format of dsa.06 (`problem.toml`, `problem.md`, `hints.md`, `solution.md`, `mistakes.md`, `test_solution.py`).
Function style (`from solution import f`). Ids `dsa.07.p001` … `p045`, folder `pNNN-slug`.

**Mix:** 14 drill, 14 applied, 12 deep, 5 challenge. Kinds: 30 code, 10 trace, 5 explain.
**One each of `assessment`:** explain = p008, trace = p013, fix = p027, build = p045.
**Tests:** compare answers as sorted lists (or sets of tuples) unless order is the point. **⚠ HAND-TRACE** marks tests with step-by-step expected output; trace them by hand before shipping (core.04.p058 lesson).
**Order inside the plan follows the chapter sections 1–17.** `Ch.` = chapter section.

## A. Recursion basics (Ch. 1–3)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 1 | Sum of a list, recursively | drill | code | `total(xs)`; empty list = 0; tests with 1, 2, 1000 items (stay under the limit) | Statement says stay under the limit, but no test shows what the learner sees at depth 5000; add one optional test or note pointing to p002. | Offer an optional second solution (iterative vs recursive) and a bonus edge shape. |
| 2 | Power by repeated halving | drill | explain | explain why the simple `power(x, n)` crashes for n=10**6 and why halving fixes it; graded by terms ("recursion limit", "depth", "log") | Answer.md is a model answer, not a rubric; add 3-4 'must mention' terms with a tick-list so the learner can mark an explanation honestly. | Allow a drawing, a table or a short example in place of prose; the answer could be graded on key terms in any order. |
| 3 | Reverse a string | drill | code | no slicing `[::-1]`; empty, 1 char, palindrome, unicode char | No random or large-input test; add a seeded random comparison with a simple reference and one big input. | Offer an optional second solution (iterative vs recursive) and a bonus edge shape. |
| 4 | Count down, then up | drill | trace | `⚠ HAND-TRACE` print order of a function that prints before and after the recursive call; ask for the exact printed lines | Trace of 8 lines; hand-check expected.txt again and ask in the follow-up why the 'up' lines print after the base case, in two lines of text. | Learners could also write the state after each step in a table first; add an optional 'change the input' follow-up and accept different spacing as long as the line values match. |
| 5 | Is it a palindrome? | drill | code | two-ends recursion; ignore nothing (plain string); odd and even length | Add a check that the input is not changed and one randomised comparison with a reference. | Offer an optional second solution (iterative vs recursive) and a bonus edge shape. |
| 6 | Flatten a nested list | deep | code | `flatten([1,[2,[3]],4])`; empty inner lists; depth 50 | No random or large-input test; add a seeded random comparison with a simple reference and one big input. | Optional harder variant (stricter space or no extra structure) with its own bonus test. |
| 7 | Greatest common divisor | drill | code | Euclid recursively; (a,0), (0,b), equal numbers, coprime | Add a check that the input is not changed and one randomised comparison with a reference. | Offer an optional second solution (iterative vs recursive) and a bonus edge shape. |
| 8 | Why does this recursion never stop? | drill | explain | four short snippets; name the missing base case or the step that does not shrink; graded by multiple-choice keywords | Answer.md is a model answer, not a rubric; add 3-4 'must mention' terms with a tick-list so the learner can mark an explanation honestly. | Allow a drawing, a table or a short example in place of prose; the answer could be graded on key terms in any order. |

## B. Call stack and recursion trees (Ch. 3–4)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 9 | Draw the call stack | drill | trace | `⚠ HAND-TRACE` maximum stack depth and total calls of `f(n)=f(n-1)+f(n-2)` for n=5 | Hand-check the 5-line expected.txt once more and add an after-answer question that explains the line most likely to be wrong; only 3 hints, so add a step-by-step table hint. | Learners could also write the state after each step in a table first; add an optional 'change the input' follow-up and accept different spacing as long as the line values match. |
| 10 | Count the calls | applied | trace | `⚠ HAND-TRACE` how many calls `fib(5)` makes without a memo (15) and the call order; no code to write | Hand-check the 4-line expected.txt once more and add an after-answer question that explains the line most likely to be wrong; only 3 hints, so add a step-by-step table hint. | Learners could also write the state after each step in a table first; add an optional 'change the input' follow-up and accept different spacing as long as the line values match. |
| 11 | Fibonacci with a memo dictionary | applied | code | `fib(300)` must finish fast; message about re-computed subproblems | Timing is checked in a subprocess with a 10 s limit, which can flake on slow laptops; keep, but also assert the call count with a counter so memoisation is verified without the clock. | The time limit accepts both memo and iterative versions. Ask for two approaches and compare their complexity; optional variant with extra constraints. |
| 12 | Depth of a nested structure | deep | code | max depth of nested lists; empty list = 1; flat list | Only 3 test functions; the depth-100 case is good but add a check that a very deep list (say 900) either works or fails with a clear message about the recursion limit. | Optional harder variant (stricter space or no extra structure) with its own bonus test. |
| 13 | Trace the recursion tree of subsets | applied | trace | `⚠ HAND-TRACE` order in which `subsets([1,2,3])` visits the nodes (preorder list given as expected output) | Hand-check the 9-line expected.txt once more and add an after-answer question that explains the line most likely to be wrong; only 3 hints, so add a step-by-step table hint. | Learners could also write the state after each step in a table first; add an optional 'change the input' follow-up and accept different spacing as long as the line values match. |
| 14 | Tower of Hanoi moves | deep | code | return list of `(from,to)` moves; n=1,2,3,4; length `2**n-1`; check each move legal by replaying | Add a check that the input is not changed and one randomised comparison with a reference. | Optional harder variant (stricter space or no extra structure) with its own bonus test. |

## C. Backtracking template and subsets (Ch. 5–6)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 15 | All subsets | drill | code | `subsets(nums)` distinct input; count `2**n`; includes `[]` | Add a check that the input is not changed and one randomised comparison with a reference. | Tests normalise with sorted subsets, so recursion, bitmask and iterative builds all pass; optional harder variant: return subsets in a specified order. |
| 16 | Subsets with duplicates | applied | trace | `⚠ HAND-TRACE` which branches the skip rule cuts when generating subsets of `[1,2,2]`; give the visited nodes | Hand-check the 9-line expected.txt once more and add an after-answer question that explains the line most likely to be wrong; only 3 hints, so add a step-by-step table hint. | Learners could also write the state after each step in a table first; add an optional 'change the input' follow-up and accept different spacing as long as the line values match. |
| 17 | Subset sum: does one exist? | applied | code | bool, early exit; negative numbers allowed; target 0 → True | Only 4 asserts; add an empty/one-element and a larger random case so edge mistakes get a named message. | The time limit accepts both memo and iterative versions. Ask for two approaches and compare their complexity; optional variant with extra constraints. |
| 18 | Count subsets with a given sum | applied | code | return count; n=20 within a time limit | Only 4 asserts; add an empty/one-element and a larger random case so edge mistakes get a named message. | The time limit accepts both memo and iterative versions. Ask for two approaches and compare their complexity; optional variant with extra constraints. |
| 19 | Binary strings of length n | drill | code | generate in lexicographic order; n=0 → `[""]` | none needed beyond a worked trace of the tricky case in solution.md (tests have messages, random and edge checks). | Tests sort results so any search order passes. Offer an optional second solution (iterative vs recursive) and a bonus edge shape. |

## D. Combinations and permutations (Ch. 7–8)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 20 | Combinations n choose k | drill | trace | `⚠ HAND-TRACE` the order of `combine(4, 2)` results and which start index each recursion level used | Hand-check the 12-line expected.txt once more and add an after-answer question that explains the line most likely to be wrong; only 3 hints, so add a step-by-step table hint. | Learners could also write the state after each step in a table first; add an optional 'change the input' follow-up and accept different spacing as long as the line values match. |
| 21 | Combination sum (reuse allowed) | applied | code | candidates distinct; target 7, `[2,3,6,7]`; no repeated multisets | Candidates may repeat; add a test with a candidate larger than the target and one with the target 0, and decide the expected output in the statement. | Tests sort results so any search order passes. Ask for two approaches and compare their complexity; optional variant with extra constraints. |
| 22 | Combination sum II (use once) | deep | code | candidates with duplicates; result has no duplicate lists | Uses a subprocess time limit; make sure the limit is generous and add a counter-based check so slow machines do not fail a correct solution. | Tests sort results so any search order passes; the time limit accepts both memo and iterative versions. Optional harder variant (stricter space or no extra structure) with its own bonus test. |
| 23 | All permutations | drill | code | `permute(nums)`; n=0, 1, 4 → 24; sorted comparison | none needed beyond a worked trace of the tricky case in solution.md (tests have messages, random and edge checks). | Result order is not pinned (sorted before compare), so swap-based and used-array permutations both pass; optional: duplicates in the input. |
| 24 | Permutations with duplicates | deep | explain | explain why sorting plus the skip rule removes duplicate permutations; graded by terms ("sorted", "used", "previous") | Answer.md is a model answer, not a rubric; add 3-4 'must mention' terms with a tick-list so the learner can mark an explanation honestly. | Allow a drawing, a table or a short example in place of prose; the answer could be graded on key terms in any order. |
| 25 | Trace: the order of swap-based permutations | deep | trace | `⚠ HAND-TRACE` the 6 permutations of `[1,2,3]` in the order the swap-based code produces them (differs from the used-array order) | Hand-check the 4-line expected.txt once more and add an after-answer question that explains the line most likely to be wrong; only 3 hints, so add a step-by-step table hint. | Learners could also write the state after each step in a table first; add an optional 'change the input' follow-up and accept different spacing as long as the line values match. |
| 26 | k-th permutation (no full generation) | challenge | code | n=9, k=200000 must be instant; factorial number system; test with brute force on small n | Mixes timing and random checks; make sure the 'big n' case fails clearly for the factorial-list approach (n=12+ is the cue) and give the factorial-number-system idea in hint 2. | Both a direct factorial-number-system answer and a limited enumeration pass for small n; optional extension: return the k-th combination too. |

## E. Pruning (Ch. 9)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 27 | Fix the slow combination sum | applied | code | `assessment = "fix"`; given a version with no pruning that times out on `target=500`; add sort + `break`; test checks count of recursive calls via a counter passed in | 1 assert(s) (line 53) have no message; add text naming the likely mistake like the other asserts in the file. | Random checks against a reference accept any correct approach. Ask for two approaches and compare their complexity; optional variant with extra constraints. |
| 28 | Count the pruned calls | applied | trace | `⚠ HAND-TRACE` number of nodes visited for subset-sum on `[3,5,8]`, target 8, with and without the `remaining < 0` check | Hand-check the 4-line expected.txt once more and add an after-answer question that explains the line most likely to be wrong; only 3 hints, so add a step-by-step table hint. | Learners could also write the state after each step in a table first; add an optional 'change the input' follow-up and accept different spacing as long as the line values match. |
| 29 | Partition into k equal subsets | challenge | code | `[4,3,2,3,5,2,1], k=4` → True; prune: sort descending, skip equal buckets | Uses a subprocess time limit; make sure the limit is generous and add a counter-based check so slow machines do not fail a correct solution. | The time limit accepts both memo and iterative versions. Hint ladder can be extended with a partial solution and an optional stricter-complexity variant. |
| 30 | Why does sorting help here? | applied | explain | explain in 3 sentences, graded by required terms ("sorted", "break", "all later") | Shortest model answer (9 lines) and only 2 hints; give a rubric of the 3 ideas expected (prune early, order of choices, skip duplicates) so self-rating is concrete. | Allow a drawing, a table or a short example in place of prose; the answer could be graded on key terms in any order. |

## F. Grid backtracking: word search (Ch. 10)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 31 | Word search | deep | code | LeetCode-style; board must be unchanged after the call (message: "you forgot to un-mark") | Random board tests use only letters A and B, so long words rarely hit the pruning path; add a board with 4-5 distinct letters and a 12-letter word. | Random checks against a reference accept any correct approach. Optional harder variant (stricter space or no extra structure) with its own bonus test. |
| 32 | Number of paths in a grid with obstacles | applied | code | 4 directions, no revisit; 3x3 open grid has 12 paths corner to corner; `⚠ HAND-TRACE` that count | Only 4 asserts; add an empty/one-element and a larger random case so edge mistakes get a named message. | Random checks against a reference accept any correct approach. Ask for two approaches and compare their complexity; optional variant with extra constraints. |
| 33 | Count islands with flood fill | deep | code | recursive DFS; also a test of a 1x1 and of a 150x1 strip using an iterative fallback | 1 assert(s) (line 74) have no message; add text naming the likely mistake like the other asserts in the file. | Random checks against a reference accept any correct approach. Optional harder variant (stricter space or no extra structure) with its own bonus test. |
| 34 | Longest path in a small grid | challenge | code | max steps visiting each cell once, start anywhere; grids up to 4x4 | Only 2 test functions: add a 1x1 grid, a fully blocked grid and a corridor so the 'longest path' tie and no-move cases are covered. | Tests sort results so any search order passes. Hint ladder can be extended with a partial solution and an optional stricter-complexity variant. |

## G. N-Queens and Sudoku (Ch. 11–12)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 35 | Count N-Queens solutions | applied | code | n=1..8 → 1,0,0,2,10,4,40,92; sets for columns and both diagonals | Only n=1..9 plus a repeat call; add n=0 (what should it return?) and say so in the statement. | Ask for two approaches and compare their complexity; optional variant with extra constraints. |
| 36 | N-Queens boards | deep | code | return boards as list of strings; each board validated by the test, not compared to a fixed list | No random or large-input test; add a seeded random comparison with a simple reference and one big input. | Boards are sorted before comparing, so any search order passes; optional variant: also accept a list of column positions. |
| 37 | Is this queen placement safe? | drill | trace | `⚠ HAND-TRACE` for a 6x6 partial placement, which column indices are free for the next row | Hand-check the 7-line expected.txt once more and add an after-answer question that explains the line most likely to be wrong; only 3 hints, so add a step-by-step table hint. | Learners could also write the state after each step in a table first; add an optional 'change the input' follow-up and accept different spacing as long as the line values match. |
| 38 | Sudoku: validate a board | drill | code | complete or partial; each row, column, box check; message names which unit failed | Large invalid-board cases are listed; add one board that is valid while incomplete with repeated digits only across boxes, which is the most common false positive. | Offer an optional second solution (iterative vs recursive) and a bonus edge shape. |
| 39 | Sudoku solver | challenge | code | one easy and one medium puzzle; solved board must satisfy `validate`; unsolvable puzzle returns `None` | Check that the board is solved in place and that an unsolvable board returns False and leaves the board unchanged; the time limit alone may hide a wrong-but-fast answer. | Any solving order passes if the result is valid; check the test verifies validity, not equality to one known solution, so alternative search orders are not rejected. |

## H. More classics (Ch. 13)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 40 | Generate parentheses | applied | trace | `⚠ HAND-TRACE` the order in which `generate_parentheses(3)` produces its 5 strings, and the `(open, close)` counts at each step | Hand-check the 14-line expected.txt once more and add an after-answer question that explains the line most likely to be wrong; only 3 hints, so add a step-by-step table hint. | Learners could also write the state after each step in a table first; add an optional 'change the input' follow-up and accept different spacing as long as the line values match. |
| 41 | Letter combinations of a phone number | applied | code | `"23"` → 9 strings; empty string → `[]` | Add a check that the input is not changed and one randomised comparison with a reference. | Ask for two approaches and compare their complexity; optional variant with extra constraints. |
| 42 | Palindrome partitioning | deep | code | `"aab"` → `[["a","a","b"],["aa","b"]]`; sorted compare | Only 4 asserts; add an empty/one-element and a larger random case so edge mistakes get a named message. | Tests sort results so any search order passes. Optional harder variant (stricter space or no extra structure) with its own bonus test. |

## I. Cost, explicit stacks and judgement (Ch. 14–17)

| # | Title | Tier | Kind | Idea / what the tests check | Quality: how to improve | Flexibility: how to improve |
|---|---|---|---|---|---|---|
| 43 | Subsets as a generator | deep | code | `iter_subsets` must be lazy: test takes `next()` 3 times on `range(40)` in under a second (starter must not `list()` the input) | The generator test uses a time limit; add an explicit laziness check (take first 3 items of a 40-item input) that does not depend on the clock. | Generator laziness is the point; both recursive yield-from and an iterative stack pass, and a mutable-list vs tuple output could be accepted. |
| 44 | Which problems need backtracking? | deep | explain | classify 8 short problem statements (backtracking, DP, greedy, plain loop) and justify one; graded by the label dictionary + keywords | Explain 'which problems need backtracking' needs a rubric table of the problems and the one-line reason for each so learners can mark themselves. | Allow a drawing, a table or a short example in place of prose; the answer could be graded on key terms in any order. |
| 45 | Build a generic backtracking engine | challenge | code | `assessment = "build"`; write a generic `backtrack(choices, is_valid, is_done)` and use it for subsets and permutations; tests run it on 3 different problems | Tests pin the exact output order of the learner's engine; state the required visiting order in the statement or compare sorted where order is not the point. | Accept any valid order for sets of results and allow learners to supply their own engine signature; optional: add a fourth problem such as palindromes using the same engine. |

## Module summary

- Trace and explain items (p004,p009,p010,p013,p016,p020,p025,p028,p037,p040 and explain p002,p008,p024,p030,p044) have no rubric beyond a model answer; add tick-lists first.
- Two bare asserts in p027 and p033: add messages naming the mistake.
- Thin tests: p034 (longest path), p012 (depth), p035 (n-queens n=0) need extra edge cases.
- Time-limited problems (p011,p017,p018,p022,p029,p039,p043,p026) rely on a subprocess clock; add counter-based checks to avoid flakiness.
- p045 pins the order of the learner's engine output; relax or document the order. Fix first: p045, p027, p033, p034, p044.

## Counts check

Tiers 14 drill / 14 applied / 12 deep / 5 challenge. Kinds: 10 trace (4, 9, 10, 13, 16, 20, 25, 28, 37, 40), 5 explain (2, 8, 24, 30, 44), 30 code.
p2 and p24 are explain, and p10, p16, p20, p40 are trace: when writing them, keep the code-style title only if you add a small function the learner must call; otherwise make them pure questions with a printed answer file.
Rules that matter more than the numbers: exactly one `assessment` of each kind, and every item above has a hand-checked test.

## Real-site problems (`external.toml`)

Not yet written for dsa.07 (the module has `external: true`). Suggested ids, to be verified when written:
LeetCode `subsets`, `subsets-ii`, `permutations`, `permutations-ii`, `combinations`, `combination-sum`, `combination-sum-ii`, `generate-parentheses`, `letter-combinations-of-a-phone-number`, `palindrome-partitioning`, `word-search`, `n-queens`, `n-queens-ii`, `sudoku-solver`, `partition-to-k-equal-sum-subsets`; CSES 1624 (Chessboard and Queens), 1623 (Apple Division), 1622 (Creating Strings).
