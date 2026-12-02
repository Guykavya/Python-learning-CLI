- **Measuring the base or the probe after fine-tuning**: the body has changed; "base" is then the fine-tuned model.
- **The majority label from the test labels**: the baseline sees the answers.
- **Bootstrap on the training split**, or on a different split per model: the comparison must be paired on the held-out reviews.
- **Standardising with test statistics**: information from the test set leaks into the probe.
- **Reporting only "1.000 vs 0.995"** and calling it a win: the interval says the probe is about as good.
- **Importing scikit-learn for the probe**: with torch loaded it does not fit in the 1 GiB limit; a logistic regression is one
  `nn.Linear` and a few lines of training.
