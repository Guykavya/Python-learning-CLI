from sklearn.tree import DecisionTreeClassifier


def depth_curve(X_tr, y_tr, X_val, y_val, depths):
    return [(d, 0.0, 0.0) for d in depths]


def best_depth(curve):
    return curve[0][0]
