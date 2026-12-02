# How over-confident is Naive Bayes?

Chapter sections 5.1 and 5.3. On the breast-cancer data, Gaussian Naive Bayes put **93%** of its test predictions above 0.999 or below 0.001,
and its Brier score was 0.076 against 0.027 for logistic regression, although its accuracy (0.924) was decent.

Write an explanation (about 200-300 words) in `answer.md`. Cover:

1. what the **independence assumption** says, and how the joint likelihood is built from it;
2. what happens when features are strongly correlated or duplicated (the cancer data have radius, perimeter and area of the same cell):
   why the probabilities run to 0 and 1;
3. why the **ranking** (and so the accuracy or AUC) can stay good while the probabilities are bad;
4. what happens to the probabilities if you **duplicate every column** (60 columns instead of 30), and why logistic regression does not
   suffer the same way;
5. what to do in practice when you need probabilities from Naive Bayes.

## After you answer

Compare with the model answer and tick the checklist.
