## Approach

A cascade pays the small model **every time** and the large model only on escalation, so its cost per request is `c_small + e · c_large`, where `e` is the share that escalates. It beats "always large" only if `e < 1 − c_small / c_large` (the chapter's break-even: 93% for a 15× price gap) **and** the validator really catches the bad replies. The validator is the weak point: a cascade with a poor validator sends wrong answers on silently.

## Code

```python
def call_cost(in_tok, out_tok, price, cached_tok=0):
    rate = price.cached_input_per_m if price.cached_input_per_m is not None else price.input_per_m
    return ((in_tok - cached_tok) * price.input_per_m + cached_tok * rate + out_tok * price.output_per_m) / 1e6


def route(question, small, large, validate, price_small, price_large, max_tokens=100):
    messages = [{"role": "user", "content": question}]

    def acceptable(r):
        return r.stop_reason == "end_turn" and validate(r) is None

    r1 = small.complete(messages, max_tokens=max_tokens)
    cost = call_cost(r1.usage.input_tokens, r1.usage.output_tokens, price_small)
    if acceptable(r1):
        return {"text": r1.text, "model": "small", "cost": cost, "escalated": False, "valid": True}
    r2 = large.complete(messages, max_tokens=max_tokens)
    cost += call_cost(r2.usage.input_tokens, r2.usage.output_tokens, price_large)
    return {"text": r2.text, "model": "large", "cost": cost, "escalated": True, "valid": acceptable(r2)}
```

## Cost

One or two calls per request.

## Another way

The chapter simulated confidence-threshold policies: escalating below confidence 0.8 gave accuracy 0.975 at `$0.0332` per call, against 0.960 at `$0.0518` for always-large and 0.858 at `$0.0035` for always-small. Here the escalation signal is a validator on the reply (format, range, schema); a model's own "confidence" is a less reliable signal. Measure the escalation rate on your own traffic before you promise savings.
