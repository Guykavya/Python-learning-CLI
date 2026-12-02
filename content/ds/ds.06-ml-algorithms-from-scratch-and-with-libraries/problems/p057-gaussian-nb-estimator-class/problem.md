# Gaussian NB estimator class

Chapter section 13.2. Package Gaussian Naive Bayes (p018) as a proper scikit-learn classifier, with the protections users expect.

`GaussianNB(var_smoothing=1e-9)`, inheriting `ClassifierMixin` then `BaseEstimator`:

- `fit(X, y)` sets `classes_`, `theta_`, `var_` (with the smoothing `var_smoothing × largest column variance`), `class_prior_` and
  `n_features_in_`; returns `self`.
- `predict_proba(X)` and `predict(X)` work through the joint log-likelihood, normalised with `logsumexp`.
- Before `fit`, `predict` and `predict_proba` raise `sklearn.exceptions.NotFittedError` (use `sklearn.utils.validation.check_is_fitted(self, "theta_")`).
- If `X` has a different number of columns than in `fit`, raise `ValueError` with a message that names both numbers.

The tests match `sklearn.naive_bayes.GaussianNB` to 1e-9, check the two errors, and tune `var_smoothing` with `GridSearchCV` (which needs
`get_params`/`set_params` and `score`).
