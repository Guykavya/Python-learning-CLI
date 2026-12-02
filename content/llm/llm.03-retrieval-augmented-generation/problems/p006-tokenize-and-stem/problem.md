# Tokenize and stem

Chapter section 3.1. Keyword search compares **terms**, not raw text: `Refunds` in a question should match `refund` in a policy. Write the chapter's two functions (`STOPWORDS` is given in `starter.py`):

- `stem(word)`: for the suffixes `"ing"`, `"ed"`, `"es"`, `"s"` **in this order**, if the word ends with the suffix **and at least 3 characters remain**, remove it and return; otherwise return the word unchanged.
- `tokenize(text, keep_stopwords=False)`: lowercase the text; find the words and numbers with `re.findall(r"-?\d+(?:\.\d+)?|[a-z]+", text.lower())` (so `2.9` and `-5` stay whole); drop words in `STOPWORDS` unless `keep_stopwords` is true; stem every remaining word; return the list in order.

## Example

```text
tokenize("Refunds are returned within 30 days")  ->  ["refund", "return", "within", "30", "day"]
```
