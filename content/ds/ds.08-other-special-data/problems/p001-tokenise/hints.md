## Hint 1

`re.findall(pattern, string)` returns every non-overlapping match. What must you do to the text **before** matching so that `Refund` and `refund` are one token?

## Hint 2

```text
pattern = r"(?u)\b\w\w+\b"       a word boundary, two or more word characters, a word boundary
return re.findall(pattern, text.lower())
```
