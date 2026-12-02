## Walk-through

The dictionary order is `evaluate, train, features, prepare`: the reverse of the data flow. A pass looks at the stages in that order,
and a stage that runs adds its outputs to `changed` for the **following** checks only.

**`["raw.csv"]`**: pass 1: `evaluate` (needs `model.pkl` or `holdout.csv`: no), `train` (no), `features` (no), `prepare` (`raw.csv`: yes;
`clean.csv` is added). Pass 2: `features` sees `clean.csv`. Pass 3: `train` sees `features.csv`. Pass 4: `evaluate` sees `model.pkl`. Pass 5:
nothing new, `progress` is `False`, the loop ends. Order of discovery = order of the data flow: `prepare, features, train, evaluate`,
5 passes.

**`["train.py"]`**: pass 1: `evaluate` no; `train` yes (adds `model.pkl`); `features`, `prepare` no. Pass 2: `evaluate` sees
`model.pkl`. Pass 3: nothing. Result `train, evaluate`, 3 passes.

**`["holdout.csv"]`**: pass 1: `evaluate` is first in the dict and qualifies at once. Pass 2: nothing. `["evaluate"]`, 2 passes. The
upstream stages do **not** rerun: their inputs did not change.

**`[]`**: pass 1 finds nothing, so `progress` stays `False` and the loop ends after one pass: `[]` in 1 passes. This is DVC's
"Data and pipelines are up to date."

## The lesson

Changing an input reruns only the stages **downstream** of it. With the stages in data-flow order a single pass would find everything
(a topological order); with a bad order the loop needs one pass per stage on the longest chain. Problem 12 writes the proper version.
