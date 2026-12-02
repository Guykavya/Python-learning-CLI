# Reason codes

Chapter section 7.3. When a lender declines an applicant it must give the **principal reasons**, in plain language. From the Shapley values of the declined applicant we take the features that **pushed the risk up** the most, skipping any feature we are not allowed or able to mention.

Write `reason_codes(phi, names, texts, forbidden=(), k=3)` returning a list of `(name, plain text, contribution)` tuples (the contribution as a Python `float`), the `k` largest **risk-increasing** contributions, largest first, with these rules:

- only features with `phi > 0` (they raise the risk); a feature at or below 0 is never a reason;
- features in `forbidden` (for example a sensitive attribute) never appear;
- a feature without an entry in `texts` is skipped too (we have no approved wording for it);
- fewer than `k` reasons are returned if fewer qualify; `[]` is a valid answer.

## Example

```text
names   = ["utilisation", "age", "income", "debt_ratio"]
phi     = [0.9, 1.5, −0.4, 0.3]
texts   = {"utilisation": "high use of credit", "income": "low income", "debt_ratio": "high debt", "age": "age"}
forbidden = ("age",), k = 3
-> [("utilisation", "high use of credit", 0.9), ("debt_ratio", "high debt", 0.3)]
```
(`age` has the largest value but is forbidden; `income` lowers the risk.)
