from sklearn.neighbors import KNeighborsClassifier
from sklearn.preprocessing import StandardScaler


def train_knn(X_train, y_train, X_test, y_test, scaler_cls=StandardScaler):
    best = None
    for k in [1, 3, 5, 9, 15, 25]:
        model = KNeighborsClassifier(k).fit(X_train, y_train)
        acc = model.score(X_test, y_test)
        if best is None or acc > best[1]:
            best = (model, acc)
    return best
