## Hint 1

Which two probability vectors does the soft term compare, and at which temperature? Which one of them needs a logarithm for `F.kl_div`?

## Hint 2

`F.kl_div(input, target)` expects `input` as **log**-probabilities and `target` as probabilities. So the student goes through
`log_softmax(student / T)` and the teacher through `softmax(teacher / T)`. Then multiply by `T * T` and mix.

## Hint 3

```text
soft = F.kl_div(log_softmax(student / T, dim=1), softmax(teacher.detach() / T, dim=1), reduction="batchmean") * T * T
hard = F.cross_entropy(student, y)
return alpha * soft + (1 - alpha) * hard
```
