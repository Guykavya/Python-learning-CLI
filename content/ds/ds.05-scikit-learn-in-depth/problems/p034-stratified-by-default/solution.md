## Walk-through

Line 1: classifier and binary labels: `StratifiedKFold`. Line 2: not a classifier: `KFold`. Line 3: `classifier=False` is enough to get `KFold`, even for 0/1 labels. Line 4: continuous `y` is never stratified: `KFold`. Line 5: 5 folds, each test fold holds one positive: `5 [1, 1, 1, 1, 1]`. Line 6: `None` means 5 folds, and a classifier with class labels is stratified; `check_cv(None)` with no `y` returns `KFold` with 5 splits.

## The lesson

Do not assume your folds are stratified: it depends on the estimator type **and** on `y`. For a regression target you must bin it yourself if you want balanced folds, and for time series you must pass a time-ordered splitter (ds.04).
