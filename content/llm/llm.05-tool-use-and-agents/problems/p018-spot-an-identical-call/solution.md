## Approach

Turn each request into a **canonical string** (sorted keys, fixed separators) so equal requests get equal keys, then count keys in a dict. The check `>= max_repeats` fires on the Nth request, so with `max_repeats=3` the first two run normally (a retry is normal) and the third is refused before it runs.

## Code

```python
def canonical(args):
    return json.dumps(args, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


class RepeatTracker:
    def __init__(self, max_repeats=3):
        if max_repeats < 2:
            raise ValueError("max_repeats must be at least 2")
        self.max_repeats, self.counts = max_repeats, {}

    def key(self, tool, args):
        return tool + "|" + canonical(args)

    def count(self, tool, args):
        return self.counts.get(self.key(tool, args), 0)

    def record(self, tool, args):
        k = self.key(tool, args)
        self.counts[k] = self.counts.get(k, 0) + 1
        return self.counts[k] >= self.max_repeats
```

## Cost

`O(size of the arguments)` per call; memory grows with the number of distinct requests in a run (bounded by the step limit).

## Another way

`collections.Counter` keyed by the canonical string. Repeat detection only sees **exact** repeats (section 5.6): a model that searches `query 1`, `query 2`, ... is caught by the step limit and token budget instead. Some agents also detect near-repeats (same tool, very similar arguments), at the risk of stopping legitimate work.
