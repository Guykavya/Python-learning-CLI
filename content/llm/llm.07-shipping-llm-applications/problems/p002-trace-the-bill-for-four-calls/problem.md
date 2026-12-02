# Trace the bill for four calls

Chapter section 2.1 and 2.2. A model call has **numbers**: tokens in, tokens out, a time and a cost. The chapter's fake backend works them out like this: the model's answer is **capped** at `max_tokens`, the latency is the time to first token plus the answer's tokens divided by the model's speed, the cost is tokens times the price per million, and a call that would take **longer than its timeout** is abandoned: you wait the whole timeout, and (in the fake) nothing is billed.

Below is that arithmetic in a few lines, with two **illustrative** models, and four calls. Hand-trace the program and write **every line it prints**, in order, in `answer.txt`. Do not run it. Watch these details:

- the third call asks for 900 tokens but `max_tokens` is 300 by default;
- the fourth call would take longer than its 5-second timeout;
- the `total` line adds the four latencies and the four costs;
- `:6.2f` pads the number to 6 characters, and `:<8` pads the text to 8 characters on the right.

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class Spec:
    id: str
    price_in: float      # dollars per million input tokens
    price_out: float     # dollars per million output tokens
    ttft: float          # seconds until the first token
    speed: float         # output tokens per second


CHAT = Spec("chat@01", 1.0, 5.0, 0.40, 60)
MINI = Spec("mini@01", 0.2, 1.0, 0.15, 120)


def call(spec, n_in, n_out, max_tokens=300, timeout=None):
    n_out = min(n_out, max_tokens)
    latency = spec.ttft + n_out / spec.speed
    if timeout is not None and latency > timeout:
        return timeout, 0.0, "timeout"
    cost = (n_in * spec.price_in + n_out * spec.price_out) / 1e6
    return latency, cost, "ok"


CALLS = [
    (CHAT, 1000, 120, {}),
    (MINI, 1000, 120, {}),
    (CHAT, 2000, 900, {}),
    (CHAT, 500, 600, {"timeout": 5.0}),
]
total_time, total_cost = 0.0, 0.0
for number, (spec, n_in, n_out, options) in enumerate(CALLS, start=1):
    latency, cost, status = call(spec, n_in, n_out, **options)
    total_time += latency
    total_cost += cost
    print(f"{number} {spec.id:<8} {status:<8}{latency:6.2f}s  ${cost:.6f}")
print(f"total {total_time:.2f}s  ${total_cost:.6f}")
```

## Example

If the first call had been `(MINI, 0, 120, {})` it would print `1 mini@01  ok        1.15s  $0.000120`: latency 0.15 + 120 / 120 = 1.15 and cost (0 x 0.2 + 120 x 1.0) / 1,000,000 = 0.000120.

## After you answer

Which call cost the most, and which of the four limits (the cap, the timeout, the speed, the price) explains it? If the provider really bills for the tokens it generated before you gave up, what would the fourth line understate?
