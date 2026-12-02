## Hint 1

Write the input size of call 1, 2, 3 for `u` and `a` and look for the pattern: call `k` has `k` user messages and `k − 1` replies. Then add up the first `n` of them: what are `1 + 2 + … + n` and `0 + 1 + … + (n − 1)`?

## Hint 2

```text
u = user_tokens + 4;  a = reply_tokens + 4
total = u * n(n+1)/2 + a * n(n-1)/2     (use // so the result stays an integer)
```
