from sklearn.metrics import silhouette_score
from sklearn.metrics import davies_bouldin_score
from sklearn.metrics import adjusted_rand_score
from scipy.stats.contingency import association
import numpy as np
import pandas as pd

class ClusteringEvaluator():
    def __init__(self, X, labels, metric="euclidean", random_state=42):
        self.labels = labels
        self.X = X

        unique_labels = set(self.labels)
        self.n_clusters = len(unique_labels - {-1})  # Noise label of DBSCAN = -1 => to exclude
        self.noise_ratio = float(np.mean(self.labels == -1))

        # Intrinsec quality of the clustering
        # At least 2 distincts groups
        n_groups = len(unique_labels)
        if 2 <= n_groups < len(self.labels):
            self.silhouette_score = float(silhouette_score(X, self.labels, metric=metric, random_state=random_state))
            self.dbi = float(davies_bouldin_score(X, self.labels))  # Closer to 0 = better (cluster dense and separated)
        else:
            self.silhouette_score = None
            self.dbi = None

    @staticmethod
    def compare_partitions(labels_a, labels_b):
        """
        Adjusted Rand Index between two clusterings (1 = identical, 0 = random)
        Rand Index is roughly : (TN + TP) / (TN + TP + FN + FP)
        Adjusted Rand Index removes "luck" from the equation
        """
        return float(adjusted_rand_score(labels_a, labels_b))


    # Link between the clustering and existing clinical attribute (or two clinical attributes)
    @staticmethod
    def cramers_v(col_a, col_b, method="cramer"):
        """
        Compute Cramér's V between two categorical 1D series/arrays.
        !! Cramer -> Absolute value of correlation for genes! (so doesn't give the direction of the association)
        """
        table = pd.crosstab(pd.Series(col_a).astype(str), pd.Series(col_b).astype(str))
        # if one variable is constante -> Cramer's V not defined
        if table.shape[0] < 2 or table.shape[1] < 2:
            return np.nan
        return float(association(table.to_numpy(), method=method))

    @staticmethod
    def cramers_v_matrix(df, columns, binary_columns=(), method="cramer"):
        """
        Return a symmetric k x k DataFrame of Cramér's V values.
        Columns in `binary_columns` (e.g. mutated genes) are binarized on the fly (0 vs mutated).
        """
        binary_set = set(binary_columns)
        prepared = {}
        for col in columns:
            if col in binary_set:
                prepared[col] = (df[col].astype(str) != "0").map({True: "Mutated", False: "Not mutated"})
            else:
                prepared[col] = df[col].astype(str)

        k = len(columns)
        mat = np.full((k, k), np.nan, dtype=float)
        for i in range(k):
            for j in range(i, k):
                # Exploit symmetry : i -> k
                val = ClusteringEvaluator.cramers_v(prepared[columns[i]], prepared[columns[j]], method=method)
                mat[i, j] = val
                mat[j, i] = val
        return pd.DataFrame(mat, index=columns, columns=columns)

    def get_cramer_coefficient(self, column, method="cramer"):
        return self.cramers_v(column, self.labels, method=method)
