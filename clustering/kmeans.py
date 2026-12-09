from sklearn.cluster import KMeans

class KMeansClustering():
    # random_state for determinism
    def __init__(self, n_clusters, random_state=42, n_init=10):
        self.n_clusters = n_clusters
        self.kmeans = KMeans(n_clusters=n_clusters, random_state=random_state, n_init=n_init)

    def fit(self, X):
        self.kmeans.fit(X)

    @property
    def labels(self):
        return self.kmeans.labels_