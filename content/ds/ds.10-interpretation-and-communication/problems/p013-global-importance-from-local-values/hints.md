## Hint 1

What does the mean of a column of signed values tell you about a feature that pushes some borrowers up and others down? Which operation makes every contribution count in the same direction before averaging?

## Hint 2

```text
mean over rows of abs(PHI)  ->  Series(index = names, name = "mean |phi|")  ->  sort descending
```
