## Approach

Validate first, change second. Sort the edits by `(start, end)`, check every neighbouring pair for overlap, and only
then build the result. Applying from the **last** edit to the first keeps all the earlier offsets valid, because an
edit only moves the text behind itself. Python's sort is stable, so two insertions at the same offset keep the given
order; because we apply in reverse, the later insertion is placed first, and the earlier one lands in front of it.

## Code

```python
def apply_edits(source, edits):
    for start, end, _text in edits:
        if start < 0 or start > end or end > len(source):
            raise ValueError(f"bad edit range: {(start, end)}")
    ordered = sorted(edits, key=lambda edit: (edit[0], edit[1]))
    for previous, current in zip(ordered, ordered[1:]):
        if current[0] < previous[1]:
            raise ValueError(f"edits overlap: {previous} and {current}")
    result = source
    for start, end, text in reversed(ordered):
        result = result[:start] + text + result[end:]
    return result
```

## Complexity

O(e log e) to sort `e` edits, plus O(e * n) for building the strings in this simple version (each slice copies the text).
A list of pieces joined once would make it O(n + e log e).

## Another way

Walk forward, copying `source[position:start]`, then the edit text, and set `position = end`. Collect the pieces in a list
and `"".join` them. It needs no reversing, and it is how real tools apply fixes. A tool like Ruff also drops
a fix that overlaps an earlier one and runs another pass; here an overlap is an error so you can see it.
