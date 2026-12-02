## Approach

A report is only trustworthy if every number is **computed and tested**. The structure follows the chapter's: global view (AUC, importance), the check by group, then individual decisions with reasons and a counterfactual; the efficiency error is the audit trail that the explanations add up. The decision rule (`p < cutoff`) is used consistently in the group table, the applicants and the counterfactual.

## Code

See `reference.py` of this problem (about 110 lines): it is the toolkit of p010, p013, p015 and p017 plus a pair-based AUC and the assembly.

## Cost

About 36 exact explanations of 10 features over 40 background rows (each 1,024 coalitions) and a small counterfactual search per declined applicant: a few seconds.

## Another way

The chapter's board report is generated from the same pieces and adds a model card, the sanity checks of section 8 (a randomised model must give different explanations; a duplicated feature splits credit) and the limits of the explanation. Extension: add a global surrogate tree and report how faithfully it copies the model; add the sampled Shapley estimator for models with too many features for enumeration.
