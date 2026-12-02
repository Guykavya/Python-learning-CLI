# Why jitter?

Chapter section 3.2. When a provider has a short outage, **every** client fails at about the same moment. If they all retry with the same deterministic backoff, the retries arrive in synchronised waves. Hand-trace this small version of the chapter's `peak_load` (no jitter) and write **every line it prints**, in order, in `answer.txt`.

```python
from collections import Counter

arrivals = Counter()
starts = [0.0, 0.0, 0.0, 0.4]                 # four clients; the last one failed 0.4 s later
for start in starts:
    t = start
    for attempt in range(1, 4):               # three retries each
        ceiling = min(8.0, 1.0 * 2 ** (attempt - 1))
        t += ceiling                          # no jitter: always wait the full ceiling
        arrivals[int(t)] += 1                 # the 1-second slot in which the retry arrives
for slot in sorted(arrivals):
    print(f"slot {slot}: {arrivals[slot]} requests")
print("busiest slot:", max(arrivals.values()), "| slots used:", len(arrivals))
```

## Example

The first client starts at 0.0 and waits 1, then 2, then 4 seconds: its retries arrive at 1.0, 3.0 and 7.0, in slots 1, 3 and 7.

## After you answer

The fourth client failed 0.4 s later, yet its retries land in the same slots. With full jitter (a random wait between 0 and the ceiling), what would happen to the busiest slot, and why does that matter to a provider that is trying to recover?
