## Hint 1

You have written every piece: the two-proportion test (p003), Welch (p004), SRM (p014), the de-duplication of p015, SMD (p010), Holm (p017) and the decision rule. The work is the **order** and the memo's shape. Write the function as eight small steps, test each one against a direct calculation, and make step 1 able to stop everything.

## Hint 2

```text
d = drop_duplicates("user");  srm_p;  balance;  if srm_p < 0.001: return memo with decision INVALID and None everywhere else
primary = two_prop(d);  adjusted = OLS(converted ~ arm + log pre_spend + platform dummies, HC1);  guardrail = welch(latency, alpha 0.10)
segments = two_prop per platform + Holm-adjusted p;  decision by priority: guardrail, adjusted CI low > 0, adjusted CI high <= 0, else inconclusive
```
