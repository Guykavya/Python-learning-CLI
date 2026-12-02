# Token and cost calculator

Chapter section 8 (the module project, `llmcost`). This problem is the module's `build` assessment. Build the library you wish you had before your first LLM bill: it answers, **before any call is made**, "for this prompt design and this traffic, on each candidate model: how many tokens, how much per call, per day and per month, how long does one call take, how many calls are in flight at the peak, and does it fit the limits?"

You write the whole library in `solution.py` (the tests import the names below from it). It reads a **spec** (JSON) and a **models file** (TOML), compares the models, and has a command-line entry point.

**Honesty built in:** the models file says whether its prices are illustrative, and the tool must warn loudly if they are. It must never present placeholder prices as real. All numbers in the tests are illustrative placeholders.

## The contract (names, fields and behaviour)

```text
Model(name, input_per_m, output_per_m, ttft_s, tokens_per_s, context_window, cached_input_per_m=None)     frozen dataclass
Spec(system_tokens=0, context_tokens=0, user_tokens=0, history_tokens=0, output_tokens=0, calls_per_day=0,
     cached_share=0.0, retry_overhead=0.0, peak_factor=1.0)       frozen dataclass; property input_tokens = system + context + user + history

estimate_tokens(text, method="chars4")  "chars4": ceil(len/4); "words": ceil(words / 0.75); "bytes": UTF-8 byte count; empty text = 0; other method -> ValueError
token_range(text) -> (low, expected, high)   low = min(word count, expected); expected = chars4; high = max(bytes, expected)
load_models(path) -> (list of Model, illustrative: bool)   TOML file: top-level `illustrative = true/false` and tables [models.<name>];
                                                           missing field -> ValueError naming the model and the field; negative price/ttft or
                                                           non-positive speed/window -> ValueError; no models -> ValueError
call_cost(model, input_tokens, output_tokens, cached_tokens=0) -> dollars (per million, cached rate for the cached tokens; ValueError if cached > input)
call_latency(model, output_tokens) -> seconds = ttft_s + output_tokens / tokens_per_s
estimate(spec, model, days=30) -> dict(model=name, per_call, per_day, per_month, latency_s, peak_per_s, peak_concurrent, fits_context)
        per_call = call_cost(input, output, cached = int(input * cached_share)) * (1 + retry_overhead); cached_share outside 0..1 -> ValueError
        peak_per_s = calls_per_day / 86400 * peak_factor; peak_concurrent = peak_per_s * latency_s; fits_context = input + output <= context_window
compare(spec, models) -> list of estimate dicts, cheapest per month first
verdict(row, budget_month=None, max_latency_s=None) -> (ok, reasons)   reasons "ok" or "; "-joined from:
        "does not fit the context window", "over budget ($X > $Y)", "too slow (Xs > Ys)"      (X with 2 decimals / 1 decimal as shown)
main(argv=None) -> int      argv: spec.json --models models.toml [--budget N] [--max-latency S]
        prints a WARNING line containing "ILLUSTRATIVE" when the models file says illustrative = true, one table row per model
        (name, PASS or FAIL, the reasons), and a last line "K of N models meet the limits" followed by "; cheapest: NAME" when K > 0.
        Returns 0 if at least one model meets the limits, 1 otherwise.
```

## What to hand in besides the tests (chapter section 8.6)

A `models.toml` with your own placeholder prices clearly marked, a `spec.json` for a feature of your own, the two runs of the tool (a passing one and an impossible one with exit status 1) and a paragraph on which assumption you trust least.
