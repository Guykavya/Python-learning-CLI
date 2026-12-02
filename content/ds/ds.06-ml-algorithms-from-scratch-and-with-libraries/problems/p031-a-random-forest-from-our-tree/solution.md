## Approach

Two sources of difference between trees, bootstrap rows and random feature subsets, make their errors less correlated, so their average has
lower variance than any single deep tree. The OOB bookkeeping gives a validation estimate for free.

## Code

See `reference.py` of this problem. The only delicate line is the class alignment:
`full[:, np.searchsorted(self.classes_, tree.classes_)] = tree.predict_proba(X)`.

## Cost

`n_trees` tree fits, each on `n` rows with `√d` features per split.

## Another way

`RandomForestClassifier(oob_score=True)` computes the same OOB estimate. Our random draws are not scikit-learn's, so only the
**distribution** of results can match ("statistical" row of the chapter's table in section 1.2).
