## Hint 1

Which of the two things changed in row 2: the distribution of the inputs, or the rule that turns inputs into churn? And in row 3?

## Hint 2

What can a monitor that only reads the inputs and the scores know about the **outcomes**? When do the outcomes arrive for a churn
model? For part 4, compare the three score PSI values with the three AUC values in the table.

## Hint 3

```text
row 2: P(x) changed, P(y|x) same, model barely uses spend -> alert = risk, investigate first (bug? which feature? harm?)
row 3: P(x) same, P(y|x) changed -> input monitor silent, AUC falls -> only outcomes show it
labels late -> cohort performance as labels arrive + proxies;  scores: label-free summary of model behaviour, not proof of quality
```
