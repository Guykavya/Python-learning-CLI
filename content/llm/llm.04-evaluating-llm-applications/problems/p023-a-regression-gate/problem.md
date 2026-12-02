# A regression gate

Chapter section 8. A change may be merged only if it does not make the system worse in ways you care about. Write `gate(base, new, rules)` that turns two evaluation summaries into a decision.

- `base` and `new` are dicts `{"dataset_hash": str, "metrics": {name: value}}`;
- if the two `dataset_hash` values differ: `ValueError` mentioning "different datasets" (their numbers are not comparable);
- `rules` is a dict whose keys are all optional:
  - `"max_drop": {metric: allowed}`: the metric is **higher-is-better**; failure when `base − new > allowed` (plus a tolerance of `1e-9`): `f"{m} dropped by {drop:.3f} (limit {allowed:.3f}): {base:.3f} -> {new:.3f}"`;
  - `"min_level": {metric: minimum}`: failure when `new < minimum`: `f"{m} = {value:.3f} is below the minimum {minimum:.3f}"`;
  - `"max_value": {metric: ceiling}` (cost, latency, false answer rate): failure when `new > ceiling`: `f"{m} = {value:.3f} is above the ceiling {ceiling:.3f}"`;
  - `"accepted": [metric, ...]`: a **deliberate trade-off**: failures of these metrics become **warnings**, with the text prefixed `"accepted trade-off: "`;
- check the three groups in the order above, each in the dict's order; a metric missing from either run → `ValueError` naming it;
- return `{"passed": no failures remain, "failures": [...], "warnings": [...]}`.
