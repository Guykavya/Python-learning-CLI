## Hint 1

Count with a `Counter`, take `sorted(counts.values(), reverse=True)[:top]` for the frequencies of rank 1, 2, 3, …. What are the x and y of the points you fit?

## Hint 2

```text
freq = sorted token counts, largest first, first `top`
rank = 1, 2, ..., len(freq)
slope = np.polyfit(log(rank), log(freq), 1)[0]
```
