# Plan-vs-problem mismatch list (2026-12-03)

Produced by comparing every `docs/plans/<id>-problem-plan.md` with the shipped problems (`problem.toml`, `starter.py`, `reference.py`, `problem.md`). **DONE 2026-12-03:** Kavya approved; the plan rows below were updated to match the shipped problems (23 rows in 12 plan files). The problems were not touched. The list is kept as a record.

Checked: 98 plans, every problem row. Row counts (plan rows vs problem folders): **all equal**. Tier column: **0 mismatches**. Assessment/kind: see B. Titles: see A. Function names written in the plan: see C.

Validation of the problems themselves is clean (`./learn validate` passes), so these are **documentation drift in the plans**, not broken problems. The recommended fix for every item is to update the plan row to match what shipped, because `problem.md` and the tests agree with each other.

## A. Title or idea differs (11 rows below a 0.6 text similarity; 2 are real changes of idea)

| Module | # | Plan says | Shipped | Verdict |
|---|---|---|---|---|
| dsa.07 | 25 | Next permutation order by hand | Trace: the order of swap-based permutations | same idea, reworded |
| dsa.07 | 45 | Backtracking template by hand (build) | Build a generic backtracking engine | same idea, reworded |
| dsa.07 | 33 | Flood fill count of islands (recursive) | Count islands with flood fill | reworded |
| dsa.08 | 4 | Last k values average | Average of the last k values | reworded |
| dsa.08 | 6 | Trace a stack | Trace: a stack after each operation | reworded |
| dsa.08 | 14 | Basic calculator with parentheses | A calculator with brackets and unary minus | **scope grew** (unary minus added) |
| dsa.08 | 19 | Backspace string compare | Compare strings with backspaces | reworded |
| dsa.10 | 48 | LCA in a BST | Lowest common ancestor in a BST | reworded |
| dsa.12 | 69 | Model it: reachability puzzle | Model it: the water jug puzzle | **made concrete** (jug puzzle) |
| dsa.14 | 53 | Count LIS | Count the longest increasing subsequences | reworded |
| core.29 | 7 | Fix: fill in `${{ }}` | Fix: fill in ${{ }} expressions | cosmetic |

## B. Kind differs (4 rows)

Plan says `code`, problem.toml says `trace`: dsa.08 p024, dsa.08 p029, dsa.09 p009, dsa.09 p030. Harmless for validation (the `assessment` field, which must be unique per module, is not set on them). They are trace problems with printed expected output.

## C. The plan names a function that the problem does not use (8 rows)

| Module | # | Plan names | Shipped defines |
|---|---|---|---|
| da.08 | 29 | `naive_and_true` | `confounder_report` |
| da.10 | 1 | `answer_first` | `headline` |
| da.12 | 25 | `safe_text` | `write_safe` |
| ds.06 | 12 | `softmax_gd` | `softmax_fit`, `softmax`, `softmax_predict_proba` |
| ds.06 | 35 | `boost_classifier` | `BoostClassifierScratch` |
| llm.02 | 4 | `build_messages_safe` | `build_safe` |
| ml.05 | 17 | `merge()` (method) | `LoRALinear` class (method name not checked here) |
| swe.03 | 27 | `transfer_many` | `Bank` class |

(Five other rows named only a generic word, such as `float`, `explain` or `fib`: false alarms.)

## Recommendation

Update the plan rows in A (2 real changes), B and C to match the shipped problems. Do not touch the problems. About 25 table cells in 12 plan files. Effort: Haiku, low.
