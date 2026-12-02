from sklearn.model_selection import GridSearchCV
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


def train_knn(X_train, y_train, X_test, y_test, scaler_cls=StandardScaler):
    pipe = make_pipeline(scaler_cls(), KNeighborsClassifier())
    search = GridSearchCV(pipe, {"kneighborsclassifier__n_neighbors": [1, 3, 5, 9, 15, 25]}, cv=5).fit(X_train, y_train)
    model = search.best_estimator_
    return model, float(model.score(X_test, y_test))
