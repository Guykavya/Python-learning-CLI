# Why the same code gives two answers

Chapter section 1. A colleague trained a churn model in March and put "test AUC 0.8412" on a slide. In June, a manager asks her to
"just rerun it". She runs the same `train.py` and gets 0.8377. She is sure she changed nothing. In the chapter you saw a smaller version
of this: the same code, the same data and a fixed split, but a random forest without a seed:

| run | test AUC |
|---|---|
| unseeded run 1 | 0.64576 |
| unseeded run 2 | 0.65678 |
| seeded run 1 | 0.65044 |
| seeded run 2 | 0.65044 |

Write your answer in `answer.md`:

1. List **five different things** that can make a rerun of `train.py` give a different number even though the file `train.py` is
   unchanged. For each, say in one sentence how it happens.
2. For each of the five, name **one fact to record** at training time that would let someone detect or remove the difference later.
3. In the table above, the seeded runs agree to the last digit. Does that prove the March result can be reproduced in June? What
   else must be true?

## Example

A good line for part 1 might start: "The data file: someone added last week's customers to `customers.csv`, so the rows differ ..."

## After you answer

Compare with the model answer and tick the checklist.
