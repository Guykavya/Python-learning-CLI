from sklearn.cluster import KMeans


def best_algorithm(name):
    return KMeans(n_clusters=2, n_init=10, random_state=0)
