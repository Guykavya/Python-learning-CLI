from sklearn.model_selection import cross_val_score
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


def train_accuracy(X, y, k):
    return 0.0


def best_k(X, y, ks, cv):
    return ks[0], {}
