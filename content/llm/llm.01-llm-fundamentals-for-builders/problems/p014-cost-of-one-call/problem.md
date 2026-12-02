# Cost of one call

Chapter section 5.1. Providers quote prices **per million tokens**, and output tokens cost several times more than input tokens. Some providers also bill input tokens that come from a **prompt cache** (an unchanged beginning of the prompt) at a lower rate.

Write `call_cost(in_tok, out_tok, price, cached_tok=0)` returning the **dollars** for one call. `price` has the attributes `input_per_m`, `output_per_m` and `cached_input_per_m` (the last one may be `None`, meaning "no cached rate"), each in dollars per million tokens (the tests define it as a small dataclass).

- `fresh = in_tok − cached_tok` input tokens are billed at `input_per_m`; the `cached_tok` cached tokens are billed at `cached_input_per_m` (**not again** at the full price); if the price has no cached rate they cost the full input rate;
- `out_tok` tokens are billed at `output_per_m`;
- `cached_tok > in_tok`, or any negative count, raises `ValueError`.

**The numbers in this problem and its tests are illustrative placeholders, not any provider's real prices.**

## Example

```text
Price(input_per_m=1.0, output_per_m=5.0, cached_input_per_m=0.1)
call_cost(2200, 250, price)         = (2200 x 1.0 + 250 x 5.0) / 1e6 = 0.00345
call_cost(1000, 100, price, 500)    = (500 x 1.0 + 500 x 0.1 + 100 x 5.0) / 1e6 = 0.00105
```
