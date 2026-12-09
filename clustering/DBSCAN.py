from sklearn.cluster import DBSCAN

class DBSCANClustering():
    def __init__(self, radius_neighbour, size_neigh, metric="euclidean"):
        self.radius_neighbour = radius_neighbour    # The max distance for points to be considered "close"
        self.size_neigh = size_neigh                # The number of neighbours to be a core point
        self.metric = metric
        self.dbscan = DBSCAN(eps=radius_neighbour, min_samples=size_neigh, metric=metric)

    def fit(self, X):
        self.dbscan.fit(X)

    @property
    def labels(self):
        return self.dbscan.labels_