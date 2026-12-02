## Walk-through

`estimate`: the JSON text `{"role": "user", "content": "xxx...x"}` is 31 characters of structure plus 70 `x`, 101 in all; `101 // 4 = 25`.

| step | sent (positions) | full | keep 2 |
|---|---|---|---|
| 1 | 0 | 20 | 20 |
| 2 | 0–2 | 20 + 30 + 400 = 450 | 450 (cut = 1: nothing old) |
| 3 | 0–4 | 450 + 30 + 1200 = 1680 | 20 + 30 + **50** + 30 + 1200 = 1330 |
| 4 | 0–6 | 1680 + 30 + 80 = 1790 | 20 + 30 + **50** + 30 + **50** + 30 + 80 = 290 |
| total | | 3940 | 2090 |

## The lesson

With the full transcript, every result is paid for again at every later step: the 1,200-token file read at step 2 is sent at steps 3 **and** 4. That is the quadratic growth of section 6.2: the bill grows with steps × size of the transcript. Compaction makes old results cheap (step 4 drops from 1,790 to 290), at the price that the model now sees only the first part of them; `truncate` would have capped the 1,200-token result when it was created, so even the full transcript would have stayed small. The token budget guard (`max_tokens`) turns this growth into a hard ceiling.

## Another way

Price it: at the illustrative $1 per million input tokens of llm.01, 3,940 tokens is $0.004; the same pattern over 12 steps with a large file read at each step is the chapter's 41,738 tokens (section 6.2), ten times more for three times the steps.
