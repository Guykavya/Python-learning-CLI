## Model answer

Exact gradient boosting sorts every feature at every node and tries every distinct value as a threshold. **Histogram** methods bucket each
feature into at most 256 bins **once**, before training (by quantiles). At a node they add up the gradients (and Hessians) per bin, a single
pass over the rows, and then scan at most 255 bin boundaries. The cost per node drops from sorting `n` values to scanning a few hundred bins,
which is why the chapter's fit went from 6.69 s to 0.10 s.

`HistGradientBoosting` shares this design with **LightGBM** (and XGBoost's `hist` mode): binned features, histogram split search, splits scored
with gradient and Hessian sums, **native missing values** (the missing rows are sent to whichever side helps, learned during training),
**early stopping** on a held-out part of the training data, and native categorical features.

Corresponding parameters: number of trees `max_iter` / `n_estimators` / `n_estimators`; step `learning_rate` in all three (XGBoost: `eta`); tree
size `max_leaf_nodes`, `max_depth` / `max_depth` / `num_leaves`; minimum leaf size `min_samples_leaf` / `min_child_weight` (a Hessian sum) /
`min_child_samples`; L2 on leaf values `l2_regularization` / `reg_lambda` / `reg_lambda`; early stopping `early_stopping, n_iter_no_change` /
`early_stopping_rounds` / an `early_stopping` callback.

When switching libraries I would: map the parameters explicitly instead of trusting defaults (LightGBM grows leaf-wise with 31 leaves, XGBoost
depth-wise with depth 6); give early stopping a **validation** split, never the test set; compare on the **same CV folds** with a paired
comparison (ds.05); fix seeds; and record the library versions with the results.

Accuracy barely changed because 256 quantile bins are fine enough: the best threshold moves by less than a bin, and boosting corrects small
imprecisions in later trees. Binning even acts as mild regularisation.

**Checklist: your answer should mention**
- [ ] features bucketed once into at most 256 bins (quantiles)
- [ ] ★ split search scans bin totals instead of sorting rows: far cheaper
- [ ] ★ shared ideas: gradient/Hessian statistics, native missing values, early stopping, categories
- [ ] the parameter correspondence (trees, learning rate, tree size, leaf size, L2, early stopping)
- [ ] defaults differ between libraries (leaf-wise vs depth-wise growth)
- [ ] early stopping on a validation split, same CV folds, versions recorded
- [ ] why accuracy is kept: bins are fine enough, later trees correct

**Rate yourself:** 3 = every point · 2 = every ★ point and most of the rest · 1 = a ★ point missing
