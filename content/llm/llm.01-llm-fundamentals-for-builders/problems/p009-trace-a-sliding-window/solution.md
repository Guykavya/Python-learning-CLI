## Walk-through

| turn | history after the user message | sent (last 3) | billed |
|---|---|---|---|
| 1 | 1 | 1 | 14 |
| 2 | 1 2 3 | 1 2 3 | 14 + 24 + 14 = 52 |
| 3 | 1 2 3 4 5 | 3 4 5 | 52 |
| 4 | 1 … 7 | 5 6 7 | 52 |
| 5 | 1 … 9 | 7 8 9 | 52 |

Total `14 + 4 × 52 = 222`. Message 1 is sent in turns 1 and 2 only.

## The lesson

Once the window is full, the cost per turn is **constant** (52), so the total grows linearly, not quadratically: compare the full strategy (problem p007). The price is memory: from turn 3 the very first message is gone. A first instruction belongs in the **system prompt**, which is sent separately and pinned, not in the window.
