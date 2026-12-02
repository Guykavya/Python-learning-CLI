## Approach

Call `k` bills `k·u + (k−1)·a`. Summing over `k = 1…n` gives `u·n(n+1)/2 + a·n(n−1)/2`. Both `n(n+1)` and `n(n−1)` are even, so integer division is exact.

## Code

```python
def billed_input(turns, user_tokens, reply_tokens):
    if turns < 0 or user_tokens < 0 or reply_tokens < 0:
        raise ValueError("turns and token counts must not be negative")
    u, a = user_tokens + 4, reply_tokens + 4
    return u * turns * (turns + 1) // 2 + a * turns * (turns - 1) // 2
```

## Cost

`O(1)`.

## Another way

The chapter's table: 20 turns of 60-token questions and 150-token replies bill 42,700 input tokens in total (here with framing, 64 and 154 per message); the last call alone carries 4,206. A sliding window (problem p008) caps the per-call size and so makes the total grow only linearly. The chapter's 4,000-token window makes the full strategy fail at turn 20.
