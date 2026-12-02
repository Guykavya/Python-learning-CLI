# Fix the comparison

Chapter section 6.2. This problem is the module's `fix` assessment. A teammate's `compare_runs(base, new)` reports "the new prompt is better, p = 0.02". You do not believe it. `base` and `new` are dicts `{case id: 0 or 1}` (1 = the answer was correct). `starter.py` has their code, with **three bugs**. Fix them.

What it must do:

- compare on the **shared** case ids only (paired); report the ids that are in only one run in `unmatched` (sorted); `n` is the number of shared ids;
- for each shared id: **improved** if `new > base`, **worsened** if `new < base`, **ties** if equal (a tie is not an improvement);
- `diff` = the mean of `new − base` over the shared ids;
- `p_value` = the **two-sided** exact sign test among the changed questions (`min(1, 2·tail(n_changed, min(improved, worsened)))`, 1.0 if nothing changed); `tail(n, k)` is given;
- `verdict`: `"better"` if `p_value < 0.05` and `improved > worsened`, `"worse"` if `p_value < 0.05` and `worsened > improved`, else `"unclear"`.
