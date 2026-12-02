# Fix the cost estimator

Chapter section 5. This problem is the module's `fix` assessment. A teammate wrote the estimator of problem p015 and its result looked "reasonable" in a quick check, but it has **three bugs**. `starter.py` is their code; find and fix the bugs (do not rewrite everything).

What the code must do (the same as p014 and p015):

- `call_cost(in_tok, out_tok, price, cached_tok=0)`: dollars; prices are per **million** tokens; the cached tokens are billed at the cached rate **instead of** the full rate (a price without a cached rate bills them at the full input rate);
- `call_latency(out_tok, speed)`: seconds for one call = time to the first token **plus** the time to write the reply;
- `estimate(...)`: as in p015 (monthly cost, latency, peak concurrency).

Every failing test names the symptom of one bug. **The numbers are illustrative placeholders, not any provider's real values.**
