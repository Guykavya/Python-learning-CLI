## Hint 1

Two dicts with the same items compare equal in Python, but you need a **key** for a counting dict, and dicts are not hashable. What text representation is the same for `{"a": 1, "b": 2}` and `{"b": 2, "a": 1}`? Why is `str(args)` not it?

## Hint 2

```text
canonical(args) = json.dumps(args, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
record(tool, args): k = tool + "|" + canonical(args); counts[k] += 1; return counts[k] >= max_repeats
count(tool, args):  counts.get(k, 0)
```
