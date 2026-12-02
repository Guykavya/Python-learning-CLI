## Walk-through

| word | first matching suffix | letters left | result |
|---|---|---|---|
| running | ing | 4 | runn |
| studies | es | 5 | studi |
| cats | s | 3 | cat |
| is | s | 1 (too short) | is |
| happily | ly | 5 | happi |
| glitches | es | 6 | glitch |
| news | s | 3 | new |
| bus | s | 2 (too short) | bus |

## The lesson

Stemming merges variants (`glitches` and `glitch` count together) but it also makes mistakes: `news` becomes `new` (a wrong merge with a different word), `running` becomes `runn` (not a word, which does not matter as long as all forms agree) and `bus` is
spared only because it is too short. Real stemmers trade precision for coverage with more careful rules, and need a language tool (NLTK is not installed here).
