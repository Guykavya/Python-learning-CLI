- **Calling it "overfitting"**: the model generalises perfectly to the offline test set; the test set shares the leak. More data or
  regularisation would not help.
- **Blaming the model class**: the same leak breaks any model, from a logistic regression to a transformer.
- **Suggesting "more unit tests"**: the code is right; the information is wrong. The checks are about data and time.
- **Splitting at random again** as the fix: a random split keeps the leak in both halves. Split by time.
- **Describing the leak without saying when the prediction is made**: the whole definition is relative to the moment `t0`.
