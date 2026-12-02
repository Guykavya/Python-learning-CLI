# Test the judge for position bias

Chapter section 5.3. When a judge compares two answers, it may prefer the **first one it sees**, whatever their quality. The tests use the chapter's `SimulatedJudge`: **not a language model**, a scripted grader whose biases we set (so we can check that our detector finds them). Its `pairwise(quality_a, quality_b)` returns `"A"` or `"B"`: for different qualities it picks the better one with probability `accuracy`; for **equal** qualities it picks `"A"` with probability `0.5 + position_bias`.

Write three functions; `judge` is any object with that `pairwise` method:

1. `first_position_rate(judge, n)`: ask `n` times to compare two answers of **equal** quality (`pairwise(1.0, 1.0)`) and return the share of `"A"` verdicts (0.0 for `n == 0`). An unbiased judge gives about 0.5.
2. `position_flip_rate(judge, pairs)`: `pairs` is a list of `(quality_x, quality_y)`. For each pair ask in **both orders**: `v1 = pairwise(x, y)` and `v2 = pairwise(y, x)`. The two verdicts are **consistent** when they name opposite positions (`v1 != v2`: the same answer won twice); a **flip** is `v1 == v2`. Return flips / `len(pairs)` (0.0 for no pairs).
3. `debiased_preference(judge, pairs)`: with the same two questions per pair, count a win for `x` when **both** orders choose `x` (`v1 == "A"` and `v2 == "B"`), a win for `y` when both choose `y` (`v1 == "B"` and `v2 == "A"`), and a **tie** otherwise (the verdict depended on the order). Return `{"x_wins", "y_wins", "ties"}`.

**Everything here is fictional and offline.** The system under test is the chapter's small question answerer (no model); the "judge" is a **simulated** grader with biases we set, not a language model.
