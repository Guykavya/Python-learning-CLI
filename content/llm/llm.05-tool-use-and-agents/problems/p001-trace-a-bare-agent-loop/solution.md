## Walk-through

| turn | reply | appended | messages | printed |
|---|---|---|---|---|
| start | | `user` (the task) | 1 | |
| 1 | call `list_dir(path="inbox")` | `tool`: `['todo.txt', 'recipe.txt']` | 2 | `turn 1: ran list_dir, 2 messages` + 2 lines |
| 2 | call `read_file(path="inbox/todo.txt")` | `tool`: `buy tent pegs\ncall Sam` | 3 | `turn 2: ran read_file, 3 messages` + 3 lines |
| 3 | text | nothing | 3 | `turn 3: text, 3 messages` (no `show`) |

Then `print(naive_agent(...))` prints the returned string `finished after 3 turns: Buy tent pegs and call Sam.`

`str(['todo.txt', 'recipe.txt'])` is `['todo.txt', 'recipe.txt']`; splitting it on whitespace gives two pieces, `['todo.txt',` and `'recipe.txt']`, so the "first three words" are just those two. `"buy tent pegs\ncall Sam".split()` is `['buy', 'tent', 'pegs', 'call', 'Sam']`: the newline is whitespace too.

## The lesson

The naive loop never appends the model's own reply (`assistant` message) to the transcript, so the model at turn 3 sees results whose requests it cannot see. The chapter's real loop (section 5.1) appends `{"role": "assistant", "tool_calls": [...]}` before the results, and every `tool` message carries the `tool_call_id` of the call it answers. The loop is stopped here only by the model choosing to answer; `outside_cap` is the only thing that would stop a model that never does (section 1.3).

## Another way

Run it, then change the second reply to repeat the first (`list_dir`) and the third to `list_dir` too: the output grows one `tool` line per turn until the cap, which is exactly the "runaway loop" of section 1.3.
