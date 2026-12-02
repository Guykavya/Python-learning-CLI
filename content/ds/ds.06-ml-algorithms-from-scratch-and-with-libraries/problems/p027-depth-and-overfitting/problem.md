# Depth and overfitting

Chapter section 6.6. A tree without limits grows until every leaf is pure: perfect on training data, worse on new data.

Write `depth_curve(X_tr, y_tr, X_val, y_val, depths)` that returns a list of `(depth, train_accuracy, val_accuracy)` tuples, one per entry
of `depths` (which may contain `None` for "no limit"), using `DecisionTreeClassifier(max_depth=depth, random_state=0)`.

Then write `best_depth(curve)` that returns the depth with the highest **validation** accuracy; on a tie, the one that comes **first** in the
curve (list the shallow depths first and that is the simplest tree).

## Example

On the chapter's cancer split (measured there with the from-scratch tree): train accuracy 0.93, 0.94, 0.98, 0.99, 1.00 for depths 1, 2, 3, 4, 6;
test accuracy stays between 0.89 and 0.92.
