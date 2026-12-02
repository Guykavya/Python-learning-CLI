## Walk-through

| run | what happens | stop | steps | executed | t |
|---|---|---|---|---|---|
| good run | list, make_dir, 2 moves in one reply, answer | `done` | 4 | 4 | 0 |
| looping (max_repeats=2) | 1st list_dir runs; the 2nd identical one is refused | `loop_detected` | 2 | 1 | 0 |
| endless (max_steps=5) | 5 different searches run; the check before call 6 stops it | `max_steps` | 5 | 5 | 0 |
| stubborn (max_consecutive_errors=2) | two steps of invalid arguments; stops before call 3 | `too_many_errors` | 2 | 0 | 0 |
| slow (25 s, deadline 60) | 25, 50 (< 60, call again), 75 (≥ 60) | `deadline` | 3 | 3 | 75 |
| user aborts | read, read, trash the copy (yes), trash notes ("abort") | `aborted_by_user` | 4 | 3 | 0 |

## The lesson

Six different guards, six different ways to end, and each count is exact because the guards run **before** the next model call. The slow run shows a subtle point: the deadline is checked before each call, so the run can **overshoot** the deadline by up to one call's latency (75 s against 60 s). If that matters, give the model call its own timeout (llm.02) as well.

## Another way

Run the program and print `[e["event"] for e in r.events]` for each run to see the guards that fired, or rerun the slow model with `max_repeats` left at 3: then `loop_detected` wins at step 3 before the deadline matters.
