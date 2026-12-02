import numpy as np


def top_words(pipe, k=6):
    names = np.asarray(pipe[0].get_feature_names_out())
    clf = pipe[-1]
    coef = np.atleast_2d(clf.coef_)
    if coef.shape[0] == 1 and len(clf.classes_) == 2:
        coef = np.vstack([-coef[0], coef[0]])
    return {cls: [str(w) for w in names[np.argsort(-coef[i], kind="stable")[:k]]] for i, cls in enumerate(clf.classes_)}
