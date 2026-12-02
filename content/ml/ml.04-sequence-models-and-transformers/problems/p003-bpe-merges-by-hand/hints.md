## Hint 1

Write the six words as tuples of characters, each with frequency 1: `(h,u,g)`, `( ,h,u,g)`, `( ,p,u,g)`, `( ,p,u,n)`, `( ,b,u,n)`,
`( ,h,u,g,s)`. Now count every adjacent pair over all six. Which pair appears in four words?

## Hint 2

After a merge, rewrite every word with the new symbol and count again from scratch. For merge 3, three pairs are tied at 2 occurrences:
list them, then apply the tie rule (compare the first symbols as strings: `" "` < `"u"`).

## Hint 3

```text
vocabulary = sorted distinct characters of the text (8 of them) + one new symbol per merge
pieces(w): start from the characters; repeatedly merge the adjacent pair with the SMALLEST merge number; stop when no pair was learned
```
