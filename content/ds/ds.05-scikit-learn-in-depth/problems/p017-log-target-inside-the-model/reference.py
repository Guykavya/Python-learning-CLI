import numpy as np
from sklearn.compose import TransformedTargetRegressor


def log_target_model(base):
    return TransformedTargetRegressor(regressor=base, func=np.log1p, inverse_func=np.expm1)
