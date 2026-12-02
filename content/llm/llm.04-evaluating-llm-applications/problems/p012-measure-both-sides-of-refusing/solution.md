## Approach

The two rates are measured on **different groups**, which is why a single accuracy hides the trade-off: a system that refuses everything has a false answer rate of 0 and a wrong refusal rate of 1; one that never refuses is the reverse. Returning the group sizes keeps the numbers honest (a rate on 3 cases is not a rate on 300), and `None` marks an unmeasurable rate.

## Code

```python
def refusal_rates(records):
    unans = [r for r in records if not r["answerable"]]
    ans = [r for r in records if r["answerable"]]
    return {"false_answer_rate": sum(not r["refused"] for r in unans) / len(unans) if unans else None, "n_unanswerable": len(unans),
            "wrong_refusal_rate": sum(r["refused"] for r in ans) / len(ans) if ans else None, "n_answerable": len(ans)}
```

## Cost

`O(n)`.

## Another way

The chapter's risk-coverage table sweeps the refusal threshold and reports answer precision, false answer rate and wrong refusal rate together. At threshold 0.8 the false answer rate was 0.00 and the wrong refusal rate 0.79: a gate that watches only the first would celebrate a broken system.
