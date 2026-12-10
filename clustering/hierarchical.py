from sklearn.cluster import AgglomerativeClustering

class HierarchicalClustering():
    def __init__(self, distance_threshold, linkage="average", metric="euclidean"):
        if linkage == "ward" and metric != "euclidean":
            raise ValueError(f"The linkage 'ward' forces the metric to be 'euclidean' and not {metric}")
        self.distance_threshold = distance_threshold
        self.linkage = linkage
        self.metric = metric
        self.hierarchical = AgglomerativeClustering(n_clusters=None, metric=metric, linkage=linkage, distance_threshold=distance_threshold)

    def fit(self, X):
        self.hierarchical.fit(X)

    @property
    def labels(self):
        return self.hierarchical.labels_