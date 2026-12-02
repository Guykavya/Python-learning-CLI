## Hint 1

Everything starts from `words`. How does the regular expression treat `2.9`, `-5` and `$12.50`? Then each function is one line on top of `normalise`.

## Hint 2

```text
words = re.findall(r"-?\d+(?:\.\d+)?|[a-z]+", text.lower());  normalise = " ".join(words)
exact_match: normalise(a) == normalise(b);  contains_phrase: normalise(phrase) in normalise(pred)
```
