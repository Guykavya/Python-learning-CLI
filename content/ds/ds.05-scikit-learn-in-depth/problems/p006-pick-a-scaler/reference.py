from sklearn.preprocessing import MinMaxScaler, RobustScaler, StandardScaler

SCALERS = {"standard": StandardScaler, "minmax": MinMaxScaler, "robust": RobustScaler}


def scale(X_train, X_test, kind):
    if kind not in SCALERS:
        raise ValueError(f"unknown scaler {kind!r}")
    s = SCALERS[kind]().fit(X_train)
    return s.transform(X_train), s.transform(X_test)
