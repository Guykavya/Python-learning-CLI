from sklearn.decomposition import PCA
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


def pca_pipeline(k, pca_cls=PCA):
    return make_pipeline(StandardScaler(), pca_cls(n_components=k), KNeighborsClassifier(5))
