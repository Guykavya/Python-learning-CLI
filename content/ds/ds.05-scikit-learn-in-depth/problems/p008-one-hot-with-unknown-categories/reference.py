import numpy as np
from sklearn.preprocessing import OneHotEncoder


def encode(train_col, test_col):
    enc = OneHotEncoder(handle_unknown="ignore", sparse_output=False)
    a = enc.fit_transform(np.array(train_col, dtype=object).reshape(-1, 1))
    b = enc.transform(np.array(test_col, dtype=object).reshape(-1, 1))
    return a, b, [str(c) for c in enc.categories_[0]]
