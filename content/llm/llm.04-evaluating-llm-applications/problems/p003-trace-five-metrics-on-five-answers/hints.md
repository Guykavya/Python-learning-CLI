## Hint 1

The source has 14 words. For B count the words it shares with the source (`items`, `within`, `30`, `days`: 4 matching, answer length 8). For C the answer has 14 words and 13 match (60 vs 30).

## Hint 2

F1 = `2·common / (len(answer) + len(source))` when counts are all 1 (precision × recall formula simplifies). B: `2·4/(8+14) = 0.36`; C: `2·13/(14+14) = 0.93`.
