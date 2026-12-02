# Split into sentences

Chapter section 2.2. The chunkers and the extractive answerer work on sentences. The chapter's rule: a sentence ends at `.`, `!` or `?` followed by whitespace and then a **capital letter, a digit, `$` or `-`** (so `2.9 kg` is not cut: no space after the dot; and `costs $6.95.` ends before the next capital). That rule cuts after abbreviations such as `Dr.` and `e.g.`; fix that.

Write `split_sentences(text)` returning the list of sentences, each stripped, without empty items:

1. Split with the chapter's regular expression: `re.split(r"(?<=[.!?])\s+(?=[A-Z0-9$-])", text.strip())`.
2. Then **re-join** a piece to the previous one (with one space) when the previous piece ends with one of these abbreviations (its last whitespace-separated word): `e.g.`, `i.e.`, `etc.`, `Dr.`, `Mr.`, `Mrs.`, `Ms.`, `vs.`, `No.`.

## Example

```text
"Dr. Smith checked it. The Aurora 3 weighs 2.9 kg. It costs $189.00 today!"
-> ["Dr. Smith checked it.", "The Aurora 3 weighs 2.9 kg.", "It costs $189.00 today!"]
```
