import numpy as np


def pd_curve(pipe, X, feature, grid):
    out = []
    for v in grid:
        Xv = X.copy()
        Xv[feature] = v
        out.append(float(np.mean(pipe.predict(Xv))))
    return np.array(out)
