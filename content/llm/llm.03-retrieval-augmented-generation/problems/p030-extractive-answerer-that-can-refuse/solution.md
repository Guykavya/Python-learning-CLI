## Walk-through

| question | terms | best sentence | coverage | result |
|---|---|---|---|---|
| How long do refunds take? | long, refund, take | "Refunds are paid within 7 business days." | 1/3 | refused (< 0.5) |
| Is return shipping free …? | return, shipp, free, defective, item | source 2, sentence 1 | 5/5 | answered [2] |
| How much does the Aurora 3 weigh? | much, aurora, 3, weigh | source 3 | 3/4 | answered [3] |
| What does the Summit 4 weigh? | summit, 4, weigh | source 3 (weigh only) | 1/3 | refused |
| Does the Aurora 3 come in red? | aurora, 3, come, red | source 3 | 2/4 = 0.5 | **answered**, wrongly |

## The lesson

Two kinds of error show up. A **wrong refusal**: "How long do refunds take?" is answerable ("within 7 business days") but the sentence says "paid within", not "take long", so coverage is low. A **wrong answer**: "Does the Aurora 3 come in red?" matches the entity (Aurora 3) but not the asked-for attribute (red), and reaches the threshold exactly. Raising the threshold to 0.6 would fix the second and keep the first wrong; the chapter's table shows this trade-off over all its questions (problem p031).
