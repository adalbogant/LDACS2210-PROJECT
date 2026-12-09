from sklearn.cluster import AgglomerativeClustering

class HierarchicalClustering():
    def __init__(self, distance_threshold, linkage="average", metric="euclidian"):
        self.distance_threshold = distance_threshold
        self.linkage = linkage
        self.metric = metric
        self.hierarchical = AgglomerativeClustering(metric=metric, linkage=linkage, distance_threshold=distance_threshold)

    def fit(self, X):
        self.hierarchical.fit(X)

    @property
    def labels(self):
        return self.hierarchical.labels_