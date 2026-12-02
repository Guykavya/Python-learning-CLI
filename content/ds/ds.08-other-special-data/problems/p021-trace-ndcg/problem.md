# Trace NDCG

Chapter section 9.2. A user has **2 relevant** items. The model's list of five items contains hits at positions 1 and 3 (1-based). Hand-trace the program and write **every line it prints**, in order, in `answer.txt` (three decimals where shown). Useful: `log2(2) = 1`, `log2(3) = 1.585`, `log2(4) = 2`.

```python
import math

hits = [1, 0, 1, 0, 0]
n_relevant = 2
dcg = sum(h / math.log2(pos + 2) for pos, h in enumerate(hits))
ideal = sum(1 / math.log2(pos + 2) for pos in range(min(n_relevant, len(hits))))
print(f"DCG {dcg:.3f}")
print(f"ideal DCG {ideal:.3f}")
print(f"NDCG {dcg / ideal:.3f}")
print("precision@5:", sum(hits) / len(hits))
```

## Example

For `hits = [0, 1]` and one relevant item: `DCG = 1/log2(3) = 0.631`, the ideal list is `[1]` with DCG 1, so `NDCG = 0.631`.

## After you answer

The list had both relevant items among the first three. What would the NDCG be if they had been at positions 4 and 5, with the same precision@5?
