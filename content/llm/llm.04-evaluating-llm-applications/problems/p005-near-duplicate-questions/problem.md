# Near-duplicate questions

Chapter sections 2.3 and 2.4. Two cases that ask for the same thing count the same fact twice, so that fact counts double in every score. Synthetic cases are the usual source. `EvalCase` is given. Write two functions:

- `near_duplicates(cases, threshold=0.8)`: for every pair of cases `(a, b)` (a before b in the list), compute the **Jaccard similarity** of their question **word sets** (`set(re.findall(r"[a-z0-9]+", question.lower()))`: `|A ∩ B| / |A ∪ B|`, 0.0 when both sets are empty). Return the pairs with similarity `>= threshold` as `(a.id, b.id, round(similarity, 2))`, in the order of the pairs (a loop over `a`, then over the later `b`).
- `drop_duplicates_of(hand, synthetic)`: remove from `synthetic` every **answerable** case whose `(gold_doc, gold_phrase)` pair is also the pair of an answerable **hand** case; unanswerable synthetic cases are always kept. Return `(kept, removed)`, both in their original order.

## Example

```text
"How much does the Aurora 3 tent weigh?" vs "How much does the Aurora 3 weigh?"   8 words ∩ 7 -> 7/8 = 0.88  (>= 0.8)
```
