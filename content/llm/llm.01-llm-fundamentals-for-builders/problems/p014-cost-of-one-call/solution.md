## Approach

A call is three bills: fresh input, cached input, output. Money is in dollars per **million** tokens, hence the `1e6`. The check `cached_tok ≤ in_tok` catches bookkeeping mistakes early: a cache cannot serve more tokens than were sent.

## Code

```python
def call_cost(in_tok, out_tok, price, cached_tok=0):
    if in_tok < 0 or out_tok < 0 or cached_tok < 0 or cached_tok > in_tok:
        raise ValueError("token counts must be non-negative and cached_tok must not exceed in_tok")
    rate = price.cached_input_per_m if price.cached_input_per_m is not None else price.input_per_m
    return ((in_tok - cached_tok) * price.input_per_m + cached_tok * rate + out_tok * price.output_per_m) / 1e6
```

## Cost

`O(1)`.

## Another way

The chapter's table for the support-reply drafter (2,200 input, 250 output tokens): small `$0.00345`, medium `$0.01035`, large `$0.05175` per call; 88% of the tokens are input but only 64% of the cost, because output tokens are priced higher. Shortening the reply is a bigger lever than shortening the prompt. Always read the current prices from the provider's page; these are placeholders.
