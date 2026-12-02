## Hint 1

`{"a": "1", "b": "2"}` and `{"b": "2", "a": "1"}` are the same labels. How can you turn a dict of labels into something that (1) can be a dictionary key and (2) is the same for both? Which built-in gives you a hashable, ordered version of `dict.items()`?

## Hint 2

Store counters as `counters[name][key] = value` and observations as `samples[name][key] = [values]`, where `key = tuple(sorted(labels.items()))` (convert keys and values with `str`). In `render`, loop over the sorted names; for each series write the lines. A bucket count is `sum(1 for v in values if v <= bound)`, so it is cumulative without extra work. Write small helpers: `number(v)`, `escape(value)` and `labels(pairs)`, and test them one by one.

## Hint 3

```text
labels(pairs) = "{" + ",".join(f'{k}="{escape(v)}"') + "}"  if pairs else ""
escape(v)     = str(v).replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")      # backslash FIRST
counter line  : f"{name}{labels(key)} {number(value)}"
histogram     : for bound in BUCKETS: f"{name}_bucket{labels(key + (('le', str(bound)),))} {count <= bound}"
                then +Inf, then _sum, then _count
return "\n".join(lines) + "\n" if lines else ""
```
