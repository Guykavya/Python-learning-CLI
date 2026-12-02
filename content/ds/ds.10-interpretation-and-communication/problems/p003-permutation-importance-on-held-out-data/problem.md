# Permutation importance on held-out data

Chapter sections 4.1 and 4.2. A risk committee asks: "Which features does the default model really use? The forest's built-in importance says the branch code matters." You trained a random forest on 14,000 borrowers' data that include a column `branch_code`, a random number from 0 to 199 with **no relationship to default**.

What the chapter measured:

| quantity | value |
|---|---|
| forest training AUC / validation AUC | 1.000 / 0.777 |
| built-in (impurity) importance of `branch_code` | 0.075, ranked 9th of 12 (about the same as `age`, 0.076, and `employment_years`, 0.080) |
| permutation importance of `branch_code` on validation data | 0.0008 AUC (standard deviation 0.0020) |
| permutation importance of `utilisation` on validation data | 0.1173 AUC |

Write a reply (about 150 to 250 words) in `answer.md` for the committee that

1. explains **why** the built-in importance gives a noise column credit (what it measures, on which data, and what it favours);
2. explains what permutation importance does instead, and why it uses held-out data;
3. says which one you would show the committee and **what that number means**, and one thing it still cannot tell them.
