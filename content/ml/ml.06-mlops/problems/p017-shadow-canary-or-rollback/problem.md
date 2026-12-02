# Shadow, canary or rollback?

Chapter section 4.3. Three ways to release, from the safest to the riskiest:

| Pattern | What happens | What you learn | Risk to users |
|---|---|---|---|
| **Shadow** | the new model gets a copy of every request; its answers are logged, never returned | agreement, latency, errors on real inputs | none |
| **Canary** | a small share (say 5%) of requests get the new model's answer | real outcomes on a slice | small, bounded |
| **Blue/green + rollback** | two full environments; switch all traffic at once; switch back if alarms fire | nothing until the switch | all or nothing, fast undo |

Three situations, in `answer.md`. For **each**, say which pattern is the right move **now**, what it protects against, and what
evidence you wait for before the next step:

- **Case A.** A new churn model passed the offline gate (the gain interval is above zero). Nobody has seen it answer a real request:
  its latency under load, its errors on odd inputs and its agreement with the live model are unknown. Management does not accept any
  customer being affected.
- **Case B.** The shadow week is over: the new model agreed with the champion on 94% of decisions, no errors, latency fine. Now you need
  real outcomes (did customers who got a retention offer stay?) but you want a bounded risk.
- **Case C.** The new model has been live for everybody for ten minutes. The error rate went from 0.1% to 6%.

Then answer: **why must the canary split be computed from the customer id**, and why is "judge the canary on day one's AUC" a
mistake?

## Example

A good answer for one case has three parts: "pattern: ...; it protects against: ...; I wait for: ...".

## After you answer

Compare with the model answer and tick the checklist.
