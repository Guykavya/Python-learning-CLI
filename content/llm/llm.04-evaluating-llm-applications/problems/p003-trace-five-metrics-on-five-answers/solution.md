## Walk-through

| answer | exact | contains "30 days" | common words / answer words / source words | F1 |
|---|---|---|---|---|
| A | True | True | 14 / 14 / 14 | 1.00 |
| B | False | True | 4 / 8 / 14 | 2·4/22 = 0.36 |
| C | False | False | 13 / 14 / 14 | 0.93 |
| D | False | True | 4 / 9 / 14 | 2·4/23 = 0.35 |
| E | False | False | 1 / 8 / 14 | 2·1/22 = 0.09 |

The matching words: B has `items`, `within`, `30`, `days`; D has `within`, `30`, `days`, `in`; E only `in`. C matches every word except `60`/`30`.

## The lesson

The wrong answer C (0.93) outscores the correct paraphrase B (0.36): F1 measures **overlap**, and one wrong digit hardly changes overlap. "Contains the gold phrase" separates B from C but cannot see D's invented claim ("refunds are paid in cash", false in this library). The refusal E fails every metric, which is right for an answerable question and wrong for an unanswerable one: scoring must know whether the case is answerable (problem p012).
