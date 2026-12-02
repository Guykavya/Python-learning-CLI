from sklearn.tree import DecisionTreeClassifier


def depth_curve(X_tr, y_tr, X_val, y_val, depths):
    rows = []
    for d in depths:
        m = DecisionTreeClassifier(max_depth=d, random_state=0).fit(X_tr, y_tr)
        rows.append((d, float(m.score(X_tr, y_tr)), float(m.score(X_val, y_val))))
    return rows


def best_depth(curve):
    top = max(v for _, _, v in curve)
    return next(d for d, _, v in curve if v == top)
