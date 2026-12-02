## Model answer

The forest's built-in importance adds up how much each feature reduced impurity in the **splits the trees made on the training data**. A deep forest memorises its training set (training AUC 1.000 against 0.777 on validation), so it keeps splitting on whatever is available, including a random code, and every split on it counts as "importance". The measure also favours features with many distinct values, because a column with 200 values offers many candidate split points and some of them look useful by chance. That is why `branch_code` gets 0.075, about the same as real features such as `age` and `employment_years`: the number says where the trees **found splits**, not what helps on new borrowers.

Permutation importance asks the question the committee cares about: **how much does the model's accuracy on data it has not seen drop when this one column is shuffled**? Shuffling destroys the column's information but keeps its distribution. If the model really uses the feature, the AUC falls (utilisation: 0.117); if it does not, nothing happens (`branch_code`: 0.0008, inside its noise of 0.002). Using held-out data matters because on the training data a memorising model would also lose accuracy when you shuffle noise it has memorised.

I would show the committee the **held-out permutation importance**: "shuffling utilisation costs 0.12 AUC; shuffling the branch code costs nothing". It measures the model's **reliance**, not the truth about borrowers: it says how much this model depends on the feature, not that the feature causes default. It also splits credit between strongly correlated features (two copies of income each look modest), so check groups of related columns together (problem p004).

**Checklist: your answer should mention**
- [ ] ★ built-in importance comes from **training data** splits (a memorising forest splits on noise)
- [ ] it favours features with **many split points** (high cardinality, continuous noise)
- [ ] ★ permutation importance shuffles one column and measures the score drop on **held-out** data
- [ ] show the committee the held-out permutation importance, with its numbers (0.075 versus 0.0008)
- [ ] it is **model reliance, not truth or causation**, and correlated features share or hide credit

**Rate yourself:** 3 = every point · 2 = every ★ point and most of the rest · 1 = a ★ point missing
