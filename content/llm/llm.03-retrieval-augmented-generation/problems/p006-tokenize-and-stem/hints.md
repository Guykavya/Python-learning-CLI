## Hint 1

`stem`: loop over the suffixes in the given order and return at the first one that applies (check the length rule). `tokenize`: the regular expression does the hard part; then filter and stem in one list comprehension.

## Hint 2

```text
stem: for suffix in ("ing", "ed", "es", "s"): if word.endswith(suffix) and len(word) - len(suffix) >= 3: return word[:-len(suffix)]
tokenize: [stem(w) for w in re.findall(...) if keep_stopwords or w not in STOPWORDS]
```
