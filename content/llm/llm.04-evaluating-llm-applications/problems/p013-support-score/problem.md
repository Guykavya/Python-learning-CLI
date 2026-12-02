# Support score

Chapter section 4.2. Does an answer say only what its sources say? A cheap proxy: the share of the answer's **content words** that appear in the sources, with one hard rule for **numbers**. Write `support_score(answer, sources)`; `words(text)` and the stop-word set `STOP` are given in `starter.py`:

- `src` = the set of `words(...)` of all sources joined with a space;
- `content` = the words of the answer that are **not** in `STOP`;
- no content words → `1.0` (nothing was claimed);
- if any content word is a **number** (`re.fullmatch(r"-?\d+(?:\.\d+)?", w)`) that is **not** in `src` → `0.0` (an invented figure is the worst kind of unsupported claim);
- otherwise `(number of content words that are in src) / len(content)`, counting repeated words each time.

## Example

```text
source "You may return unused items within 30 days."
"Within 30 days."                     ->  1.0
"Within 60 days."                     ->  0.0   (60 is not in the source)
"Within 30 days, and refunds are paid in cash."  ->  0.5   (within, 30, days found; refunds, paid, cash not: 3 of 6)
```
