## Hint 1

One row per text; one `+=` per distinct word. Which function gives the same number for the same string in every process? How do you read bit 16 of an integer?

## Hint 2

```text
for word, count in Counter(tokenize(text)).items(): h = zlib.crc32(word.encode()); out[row, h % dim] += (1 if (h >> 16) & 1 else -1) * (1 + log(count))
return rows / their norms (zero rows stay zero)
```
