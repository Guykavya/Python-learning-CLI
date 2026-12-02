## Hint 1

You have every piece: exact Shapley values (p010) of the **log-odds**, the importance (p013), reason codes (p015), the counterfactual (p017), the group table (p019 for the idea) and the pair-based AUC. Write the function as five small steps and test each on its own before joining them. Which scale must the Shapley values use so that they add up to `decision_function`, and why do the counterfactual and the decision use probabilities?

## Hint 2

```text
bg = X_train.sample(n_background, random_state=seed);  p = proba(X_test);  log_odds(A) = model.decision_function(DataFrame(A, columns))
importance: 30 rows -> exact phi each -> mean |phi|;   groups: loop over the values of group_column
applicants: approve if p < cutoff;  else phi -> reason_codes(...) and counterfactual(proba, x, names, actionable, cutoff, scale = X_train.std())
efficiency_error = max |sum(phi) + base - fx|
```
