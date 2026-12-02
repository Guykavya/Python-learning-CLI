## Hint 1

`replies` holds the positions of the assistant messages: 1, 3, 5, 7. Step `k` sends `transcript[:r]`, everything **before** reply `k`. Write the four slices down. In `compact_sizes`, which indices are "old" (`0 < i < cut`, with `cut = len(sent) - 2`)? Only `tool` messages among them are capped.

## Hint 2

```text
estimate: len('{"role": "user", "content": "' + 70 x + '"}') = 101 -> 101 // 4
full:   step 2 = 20 + 30 + 400; step 3 adds 30 + 1200; step 4 adds 30 + 80
keep 2: step 3 sends 5 messages, cut = 3 -> index 2 (400) becomes 50
        step 4 sends 7 messages, cut = 5 -> indices 2 (400) and 4 (1200) become 50
```
