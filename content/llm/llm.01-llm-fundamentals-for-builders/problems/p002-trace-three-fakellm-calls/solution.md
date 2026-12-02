## Walk-through

| call | input | output | stop | latency |
|---|---|---|---|---|
| 1 | "In one sentence, what is a token?" 33 chars = 9 tokens + 4 = **13** | the 93-character reply = 24 tokens, below the cap of 100 | end_turn | 0.4 + 24/60 = **0.80** |
| 2 | "Tell me about tokens." 21 chars = 6 + 4 = **10** | 26 chars = 7 tokens > 5: cut to 20 chars = **5** | max_tokens | 0.4 + 5/60 = 0.483 → **0.48** |
| 3 | "Hi" = 1 + 4 = 5, system "Be brief." 9 chars = 3 + 4 = 7, total **12** | "Hello!" 6 chars = **2** | end_turn | 0.4 + 2/60 = 0.433 → **0.43** |

The last line counts the recorded replies: 3.

## The lesson

The cut-off reply prints like any other line: only `max_tokens` in the third column tells you the text is incomplete. Also note that the input of call 2 is billed in full and its output only for the 5 tokens that were produced.
