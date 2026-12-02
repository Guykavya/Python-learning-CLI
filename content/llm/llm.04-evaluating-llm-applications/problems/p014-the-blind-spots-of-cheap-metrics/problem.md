# The blind spots of cheap metrics

Chapter section 4.2. The five answers of problem p003, scored with every cheap metric (question: "How long do I have to return an unused item?"; the source says "…within 30 days of delivery."):

| answer | exact | contains "30 days" | token F1 | ROUGE-1 recall | support |
|---|---|---|---|---|---|
| A verbatim copy | True | True | 1.00 | 1.00 | 1.00 |
| B correct paraphrase ("Items can be sent back within 30 days.") | False | True | 0.36 | 0.29 | 0.57 |
| C wrong number, near-copy ("…within 60 days of delivery.") | False | False | 0.93 | 0.93 | 0.00 |
| D correct plus invented claim ("Within 30 days, and refunds are paid in cash.") | False | True | 0.35 | 0.29 | 0.50 |
| E refusal | False | False | 0.09 | 0.07 | 0.00 |

Write in `answer.md` (about 250 to 350 words): for **each metric** (exact match, contains-phrase, token F1, support) say what it gets wrong on this table, and which other check catches it; then say how you would combine the metrics for the system's headline correctness, and why refusals need their own handling.
