## Hint 1

Keep three things on paper: the clock, `failures` and `opened_at`. The state is computed each time from them: `opened_at is None` → closed; `now − opened_at >= 30` → half-open; else open.

## Hint 2

Which event sets `opened_at` for the first time, and to what value? At every `wait` line, recompute `now − opened_at` and compare it with 30: which state does that give? Which events set `opened_at` again, and which one resets `failures` to 0?
