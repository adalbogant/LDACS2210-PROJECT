from sklearn.metrics import silhouette_score
from sklearn.metrics import davies_bouldin_score
from sklearn.metrics import adjusted_rand_score
from scipy.stats.contingency import association
import numpy as np

class ClusteringEvaluator():
    def __init__(self, X, labels, metric="euclidean", random_state=42):
        self.labels = labels
        self.X = X
        # Intrinsec quality of the clustering
        self.silhouette_score = silhouette_score(X, labels, metric=metric, random_state=random_state)
        self.dbi = davies_bouldin_score(X, labels)  # Closer to 0 = better (cluster dense and separated)


    # Link between the clustering and existing clinical attribute
    def compare_to_clinical_attributes(self, column):
        # Column corresponds to a dataframe column (e.g. data_utils.df["cohort"])
        return adjusted_rand_score(self.labels, column) # Closer to 1  = better (partitions more similar)

    def get_cramer_coefficient(self, column, method="cramer"):
        # Column is a column of the dataframe (e.g. data_utils.df["cohort"])
        # mat is a matrix with two columns : the first is the dataset column, the second the labels
        # We want the association between them
        mat = np.column_stack(column, self.labels)
        return association(mat, method=method)
