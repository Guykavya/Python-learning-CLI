from sklearn.impute import SimpleImputer


def impute(X_train, X_test):
    imp = SimpleImputer(strategy="median", add_indicator=True).fit(X_train)
    return imp.transform(X_train), imp.transform(X_test)
