## Model answer

**What is wrong with the sentence**

1. **"Because of" claims too much.** Shapley values describe what the **model** did, not why the borrower will default or what would happen if the debt ratio changed. They are not causal; the model may use a feature only because it is correlated with the real cause.
2. **Missing background.** The numbers answer "why is this borrower riskier than the *reference* borrowers?" and the reference was not named. Against all borrowers the base value is −2.22 and income contributes 0.322; against low-risk borrowers the base is −3.32 and the same income contributes 0.601, with the same prediction (+2.70) and the same model. A different question, different numbers.
3. **Correlated copies split the credit arbitrarily.** `income` and `income_k` carry the same information; across four forests the **sum** is stable (0.054 to 0.064), but the **split** moves (income_k gets between a third and a half of it). "income_k is unimportant" is false; "the model relies on income, whichever column carries it" is true.
4. **Not "the" reason.** The largest contribution is utilisation (+2.69), not the debt ratio (+0.76); the sentence picks the reasons for the story, not from the table. Also the contributions of an interaction (high utilisation with high debt) are split by a convention, so a single bar hides the pair.
5. **Approximation noise** if the values were sampled, and an unrepresentative background changes the numbers.

**A better sentence**

"Compared with an average borrower, the model's risk score for this applicant is raised mainly by utilisation, and also by debt ratio, delinquencies and income (background: 100 random borrowers from the development data). The model uses income-related columns together, so their separate shares should not be read on their own. These are statements about the model, not about what would cause this borrower to default."

**Checklist: your answer should mention**
- [ ] ★ explanations describe the **model**, not the world; no causal claim ("because of")
- [ ] ★ the result depends on the **background** (income 0.322 against 0.601): state it
- [ ] correlated or duplicated features split credit arbitrarily (sum stable, split not)
- [ ] the largest contribution is utilisation, not the debt ratio: report what the table shows
- [ ] a rewritten sentence that names the background and says "the model", not "the borrower will"

**Rate yourself:** 3 = every point · 2 = every ★ point and most of the rest · 1 = a ★ point missing
