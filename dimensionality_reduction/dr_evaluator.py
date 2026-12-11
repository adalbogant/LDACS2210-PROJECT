import numpy as np
from scipy.spatial.distance import cdist


class DREvaluator:
    def __init__(self, X_hd):
        """
        X_hd : (N, D) matrix with initial z-scores for all patients
        """
        self.X_hd = np.asarray(X_hd, dtype=float)
        self.N = self.X_hd.shape[0]
        self._r_hd = None
        self._cache = {}

    @staticmethod
    def _pairwise_ranks(X):
        D = cdist(X, X, metric="euclidean")
        # TODO : what : Forcer la diagonale à -1 garantit que chaque point est strictement son propre rang 0
        np.fill_diagonal(D, -1.0)
        return np.argsort(np.argsort(D, axis=1), axis=1)

    def _get_hd_ranks(self):
        if self._r_hd is None:
            self._r_hd = self._pairwise_ranks(self.X_hd)
        return self._r_hd

    def compute_rnx(self, X_2d, cache_key=None):
        """
        Return a dictionary {'K': array of the used Ks, 'r_nx': array of computed R_NX(K), 'auc': float}
        """
        if cache_key is not None and cache_key in self._cache:
            return self._cache[cache_key]

        r_hd = self._get_hd_ranks()
        r_ld = self._pairwise_ranks(np.asarray(X_2d, dtype=float))

        N = self.N
        max_rank = np.maximum(r_hd, r_ld)
        # counts[K - 1] = # of pairs (i != j) such that max(r_hd, r_ld) == K
        counts = np.bincount(max_rank.ravel(), minlength=N)[1:]
        cum_counts = np.cumsum(counts)

        K = np.arange(1, N - 1)
        q_nx = cum_counts[:-1] / (K * N)
        r_nx = ((N - 1) * q_nx - K) / (N - 1 - K)
        auc = float(np.sum(r_nx / K) / np.sum(1.0 / K))

        # TODO : what ? Sous-échantillonnage log pour l'affichage Plotly (exact pour K <= 50, puis espacé en log)
        # Compute AUC with all K (from 1 to N-2)
        idx_small = np.arange(0, min(50, len(K)))
        idx_large = np.unique(
            np.geomspace(50, len(K) - 1, num=150).astype(int)
        ) if len(K) > 50 else np.array([], dtype=int)
        plot_idx = np.concatenate([idx_small, idx_large])

        result = {
            "K": K[plot_idx],
            "r_nx": r_nx[plot_idx],
            "auc": auc,
        }
        if cache_key is not None:
            self._cache[cache_key] = result
        return result