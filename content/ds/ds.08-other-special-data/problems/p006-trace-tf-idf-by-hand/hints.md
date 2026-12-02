## Hint 1

Document frequencies: `blue` is in all 3 documents, `green` in documents 2 and 3, `red` in documents 1 and 3. Document 1 is `red red blue`: counts `blue 1, green 0, red 2` (in vocabulary order).

## Hint 2

Raw row `[1·1.000, 0, 2·1.288] = [1.000, 0, 2.575]`; its length is `√(1 + 6.633) = 2.763`; divide each entry by it: `1/2.763 = 0.362`, `2.575/2.763 = 0.932`.
