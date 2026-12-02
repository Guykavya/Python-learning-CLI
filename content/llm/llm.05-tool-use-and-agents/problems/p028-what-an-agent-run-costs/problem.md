# What an agent run costs

Chapter sections 6.2 and 7.3. A model keeps no memory between calls, so an agent re-sends the **whole transcript** at every step. Here a 4-step run is priced by counting the tokens sent at each step, first with the full transcript, then with old tool results compacted (the chapter's `compact` idea, keeping the last 2 messages in full and capping older tool results at 50 tokens).

The first line checks the chapter's `estimate_tokens` on one small message; after that, every message's token count is **given** (the second number of each pair), so the arithmetic is yours.

Hand-trace the program and write **every line it prints**, in order, in `answer.txt`.

```python
import json


def estimate_tokens(obj):
    """The chapter's estimate (section 1.2): about 4 characters of JSON per token."""
    return max(1, len(json.dumps(obj, default=str)) // 4)


print("estimate:", estimate_tokens({"role": "user", "content": "x" * 70}))

# The transcript of a 4-step run: (role, tokens of that message). Step k sends every message before reply k.
transcript = [("user", 20), ("assistant", 30), ("tool", 400), ("assistant", 30), ("tool", 1200),
              ("assistant", 30), ("tool", 80), ("assistant", 40)]
replies = [i for i, (role, _) in enumerate(transcript) if role == "assistant"]


def compact_sizes(messages, keep, max_old=50):
    """Like the chapter's compact: tool messages older than the last `keep` cost at most max_old tokens."""
    cut = len(messages) - keep
    return [min(t, max_old) if 0 < i < cut and role == "tool" else t for i, (role, t) in enumerate(messages)]


for label, keep in [("full", None), ("keep 2", 2)]:
    total = 0
    for step, r in enumerate(replies, start=1):
        sent = transcript[:r]
        sizes = [t for _, t in sent] if keep is None else compact_sizes(sent, keep)
        total += sum(sizes)
        print(f"{label} step {step}: sends {sum(sizes)}")
    print(f"{label} total: {total}")
```

`json.dumps` of a dict uses `", "` between items and `": "` after keys (one space each).

## Example

Step 1 sends only the task (the transcript before the first reply), so both sections start with `... step 1: sends 20`.

## After you answer

How does the step-4 cost of the full transcript compare with step 2's? Which single message is responsible for most of the bill, and what would the chapter's `truncate` (section 2.4) have done to it **before** it ever entered the transcript?
