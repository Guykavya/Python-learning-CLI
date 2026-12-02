## Hint 1

For each case ask: has the model already answered real customers? Who would be affected if it is wrong? Which kind of evidence do you
still lack?

## Hint 2

Shadow gives technical facts without risk but no outcomes. A canary gives outcomes with bounded risk. A rollback is for when the evidence
that something is wrong has already arrived. For the last question, think about what happens if the same person is sometimes sent to the
old model and sometimes to the new one.

## Hint 3

```text
A: nobody has seen it run live        -> shadow:   protects against crashes, latency, schema surprises
B: technical checks done, need effects -> canary:  5% sticky, rest is control, wait for guardrails then outcomes
C: hard failure in production         -> rollback: move the alias back now, investigate after
split by hash(salt:id): sticky + reproducible + nested; day-one AUC on 5% with delayed labels is noise
```
