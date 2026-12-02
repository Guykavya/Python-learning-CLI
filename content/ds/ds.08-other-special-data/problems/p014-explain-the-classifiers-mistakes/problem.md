# Explain the classifier's mistakes

Chapter section 6 (the outcome of the module). A classifier is useful only if you can say **why it is wrong and what to do about it**. Here is the evidence from the chapter's two datasets.

**A. Support tickets** (4 categories), TF-IDF + logistic regression, sealed test set of 600 tickets: accuracy 0.920, **48 errors**. Confusion matrix (rows = true class):

| | pred billing | pred bug | pred login | pred shipping |
|---|---|---|---|---|
| true billing | 135 | 5 | 4 | 3 |
| true bug | 4 | 134 | 5 | 4 |
| true login | 5 | 5 | 137 | 5 |
| true shipping | 3 | 2 | 3 | 146 |

Three of the mistakes, and the exact explanation of the first (contributions of words to the predicted class):

```text
Again can not emaail locked hi since for can refund with toay you to bloked.     true login    predicted billing
Isue broken the and courier crsah hi arrved brkoen.                              true bug      predicted shipping
Since a hello yesterday thanks receipt and.                                      true shipping predicted billing

first mistake: score 0.334 for billing (next best 0.139)
  for     : refund +0.361, with +0.067, 'can refund' +0.064, 'refund with' +0.046, hi +0.038
  against : locked -0.119, toay -0.030, emaail -0.027, to -0.024, since -0.022
```

Slice tables of the test errors (error rate and rows):

| slice | rows | error rate |
|---|---|---|
| short (8 words or fewer) | 135 | 0.126 |
| medium (9-11) | 188 | 0.090 |
| long (12 or more) | 277 | 0.051 |
| no unknown (misspelt) words | 485 | 0.082 |
| up to 15% unknown words | 105 | 0.067 |
| more than 15% unknown words | 10 | 0.100 |
| confidence gap below 0.1 ("close call") | 36 | 0.639 |
| confidence gap 0.1 to 0.3 | 47 | 0.191 |
| confidence gap above 0.3 ("decisive") | 517 | 0.031 |

**B. Product reviews** (positive / negative, with phrases such as "not bad"): a unigram model has accuracy 0.714; the error rate is **0.616** on reviews that contain "not" and 0.093 on the others. Its explanation of the (positive) review "the item was not bad": predicted negative; for: `bad +0.778`; against: `not -0.030`
(the weight of `not` is 0.087, of `bad` -1.317). After adding **bigrams**, the error rate on the negation slice falls to **0.036** (overall accuracy 0.928), and the same review is classified positive with `not bad +2.609` as the main reason.

Write an analysis (about 300-400 words) in `answer.md` in the chapter's shape **finding, evidence, cause, action, expected effect**:

1. the cause of the review model's mistakes, with the evidence that proves it (and how the fix was checked);
2. what the ticket slices say: which hypotheses are **supported**, which one is **not**, and what you would do with each;
3. how you would use the model's own confidence;
4. what remains wrong after the fix, and why a bag of n-grams cannot remove it.

## After you answer

Compare with the model answer and tick the checklist.
