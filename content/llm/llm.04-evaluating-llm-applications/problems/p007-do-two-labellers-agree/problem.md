# Do two labellers agree?

Chapter section 2.5. If two people label the same answers and disagree often, the labels (and any score built on them) are shaky. Raw agreement is misleading when one label is common: two people who both say "correct" 90% of the time agree 81% of the time by chance. **Cohen's kappa** corrects for that.

Write `cohens_kappa(a, b)` for two lists of labels of the same length:

- `observed` = share of positions where `a[i] == b[i]`;
- `expected` = `Σ over labels (share of a with that label) × (share of b with that label)`;
- `kappa = (observed − expected) / (1 − expected)`; if `expected == 1` (both always use the same single label) return `1.0`;
- empty lists or lists of different length → `ValueError`.

Kappa is 1 for perfect agreement, 0 for chance level, negative for worse than chance.

## Example

```text
a = [1,1,1,1,1,1,0,0,0,0]   b = [1,1,1,1,1,0,0,0,0,1]      observed 8/10 = 0.8, expected 0.6·0.6 + 0.4·0.4 = 0.52  ->  kappa = 0.28 / 0.48 = 0.5833
```
