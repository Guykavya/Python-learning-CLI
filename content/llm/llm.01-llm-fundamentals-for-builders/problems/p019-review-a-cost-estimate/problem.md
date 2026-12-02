# Review a cost estimate

Chapters 3, 5 and 7. A teammate sends this one-page estimate for a help-desk chat assistant and asks you to approve it. Read it as a reviewer. **The prices below are the teammate's, illustrative, not any provider's.**

> **Estimate: help-desk chat assistant**
>
> - A typical conversation has **10 turns**. A customer message is about **100 tokens**. The assistant's reply is "about as long as the question", so **100 tokens**.
> - Cost of one turn: 100 input + 100 output tokens. Prices (from the provider's page, they **will not change**): input **$3** per million tokens, output **$15** per million.
> - Cost of one conversation: 10 × (100 × 3 + 100 × 15) / 1,000,000 = **$0.018**.
> - Traffic: **1,000 conversations a day** on average, 30 days: **$540 a month**.
> - Capacity: 1,000 conversations a day is about 0.01 a second: **one worker is enough**.
> - Conclusion: well within the **$600** budget; no further checks needed.

Write in `answer.md` (about 250 to 350 words) a review that

1. finds the **five** problems in this estimate (each in one or two sentences, with the chapter idea behind it);
2. proposes **one concrete fix** for each;
3. redoes the money with these better assumptions and shows by how much the monthly figure changes: replies of **300 tokens** (measured on 50 real replies), the full history re-sent on every turn, and **5% extra cost for retries**.
