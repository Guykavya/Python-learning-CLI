# Histogram boosting in place of LightGBM

Chapter section 8.5. XGBoost and LightGBM are not installed in this course environment, but scikit-learn's `HistGradientBoostingRegressor`
/ `Classifier` implements the same core idea. On 15,000 rows the chapter measured: exact `GradientBoostingRegressor` 6.69 s, test MSE 1.225;
`HistGradientBoostingRegressor` 0.10 s, test MSE 1.217 (machine-specific times).

Write an explanation (about 200-300 words) in `answer.md`. Cover:

1. what **binning** does (how many bins, when it happens) and why it makes the split search so much faster;
2. what `HistGradientBoosting` shares with LightGBM and XGBoost: binned features and histogram split search, gradient **and** Hessian
   statistics, native **missing values**, **early stopping**, categorical support;
3. the parameter names that correspond (number of trees, learning rate, tree size, minimum leaf size, L2 on leaf values, early stopping),
   using the chapter's table;
4. what you would **check** when moving a model from `HistGradientBoosting` to XGBoost or LightGBM on your own machine (defaults differ,
   early stopping data, the same CV folds, versions recorded);
5. why the faster method lost almost no accuracy here.

## After you answer

Compare with the model answer and tick the checklist.
