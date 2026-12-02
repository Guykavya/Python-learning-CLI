## Hint 1

Split the records into two groups first; each rate has its own denominator. Which group does a refusal count against, and which group does an answer count against?

## Hint 2

```text
unans = not answerable;  ans = answerable
false_answer_rate = (unanswered-but-answered count) / len(unans) if unans else None;  wrong_refusal_rate = refused / len(ans) if ans else None
```
