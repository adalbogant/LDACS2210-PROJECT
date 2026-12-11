import pandas as pd
from utils_class.data_utils import DataUtils
from clustering.kmeans import KMeansClustering
from clustering.hierarchical import HierarchicalClustering
from clustering.DBSCAN import DBSCANClustering
from dimensionality_reduction.pca_reduced_data_utils import PCAReducedDataUtils
from dimensionality_reduction.tsne_data_utils import TSNEUtils

class ClusteringWorkflow():
    """
        Workflow from the parameters for the mRNA z-scores visualisations to the 2D matrix and possibly labels for the figure in ClusteringFigures
        Parameters : 
            - Underlaying explained variance ratio for the PCA -> to input to the clustering algorithm
            - Clustering algorithm & ad hoc parameters
                * For KMeans : number of clusters
                * For Hierarchical : linkage, cutoff value and metric
                * For DBSCAN : epsilon (size of neighbourhood), min points to be a core point, metric
            - Coloring (labels from the clustering OR categorical clinical attribute)
            - Dimensionality reduction algorithm & ad hoc parameters
                * PCA
                * t-SNE : parameter perplexity

        Workflow:
            1. Get input dataframe for the clustering (reduced by PCA given a explained variance ratio, filtered)
            2. Compute the clustering -> return the labels
            3. Compute the embedding 2D -> return the 2D matrix
            4. Compute the coloring -> labels or given a clinical attribute
    
    """
    def __init__(self, data_utils:DataUtils, pca_utils:PCAReducedDataUtils):
        self.data = data_utils
        self.pca_utils = pca_utils
        self._clustering_cache = {}     # Avoid recomputing the clustering each time something is filtered

    def get_clustering_input(self, pca_explained_var):
        df_reduced_zscores = self.pca_utils.get_df_reduced_zscores(pca_explained_var)
        n_components = self.pca_utils.get_nb_components(pca_explained_var)
        X = df_reduced_zscores[[f"PC{i+1}" for i in range(n_components)]].to_numpy()
        patient_ids = df_reduced_zscores["patient_id"].to_numpy()
        return X, patient_ids

    def compute_clustering(self, X, clustering_algo, clustering_params):
        # clustering_params : dictionary of type : 
        #   {"name_param" : value} (e.g. {"n_clusters": 4}) 
        # The params must be named after the name of arguments in the corresponding class constructor signature
        match clustering_algo:
            case "kmeans":
                clustering = KMeansClustering(n_clusters=clustering_params["n_clusters"])
            case "hierarchical":
                clustering = HierarchicalClustering(distance_threshold=clustering_params["distance_threshold"], 
                                                    linkage=clustering_params.get("linkage", "average"),
                                                    metric=clustering_params.get("metric", "euclidean"))
            case "dbscan":
                clustering = DBSCANClustering(radius_neighbour=clustering_params["radius_neighbour"], 
                                            size_neigh=clustering_params["size_neigh"],
                                            metric=clustering_params.get("metric", "euclidean"))
            case None:
                return None
            case _:
                raise ValueError("Non implemented clustering algorithm")

        clustering.fit(X)
        return clustering.labels

    def compute_2D(self, df_filtered, dr_algo, dr_params):
        match dr_algo:
            case "pca":
                dr = PCAReducedDataUtils(self.data)
                return dr.get_matrix_2d_zscores(df_filtered)
            case "tsne":
                dr = TSNEUtils(self.data)
                return dr.get_matrix_2d_zscores(df_filtered, perplexity=dr_params["perplexity"])
            case _:
                raise ValueError("Non implemented dimensionality reduction algorithm")

        return dr.get_matrix_2d_zscores(df_filtered)

    def get_coloring_values(self, df_filtered, labels, coloring):
        # Coloring : either cluster (for the labels obtained) or the name of a categorical clinical attribute
        if coloring == "cluster":
            if labels is None:
                raise ValueError("Clustering is disabled")
            return labels

        return df_filtered[coloring].to_numpy()

    def compute_cluster_store(self, pca_explained_var, clustering_algo, clustering_params):
        if clustering_algo is None:
            return None

        cache_key = (
            pca_explained_var,
            clustering_algo,
            tuple(sorted(clustering_params.items())),
        )
        if cache_key not in self._clustering_cache:
            X_all, all_patient_ids = self.get_clustering_input(pca_explained_var)
            labels_all = self.compute_clustering(X_all, clustering_algo, clustering_params)
            unique_clusters = sorted(set(labels_all))
            self._clustering_cache[cache_key] = {
                "labels": {str(int(pid)): int(lbl) for pid, lbl in zip(all_patient_ids, labels_all)},
                # Categorical variable only if n_clusters < 12 (because we only have 11 colors, and it's just too much otherwise)
                "categories": [str(int(c)) for c in unique_clusters] if len(unique_clusters) < 12 else None,
            }

        return self._clustering_cache[cache_key]

    def run_workflow(self, df_filtered, pca_explained_var,
                        clustering_algo, clustering_params,
                        dr_algo, dr_params,
                        coloring):

        labels = None
        all_categories = None

        if clustering_algo is not None:
            # Cache key with the clustering parameters
            cache_key = (
                pca_explained_var,
                clustering_algo,
                tuple(sorted(clustering_params.items())),
            )
            if cache_key not in self._clustering_cache:
                X_all, all_patient_ids = self.get_clustering_input(pca_explained_var)
                labels_all = self.compute_clustering(X_all, clustering_algo, clustering_params)
                self._clustering_cache[cache_key] = pd.DataFrame({
                    "patient_id": all_patient_ids,
                    "cluster": labels_all,
                })

            df_labels_all = self._clustering_cache[cache_key]

            # Filter labels for df_filtered
            labels = (
                df_filtered[["patient_id"]]
                .merge(df_labels_all, on="patient_id", how="left", validate="one_to_one", sort=False)["cluster"]
                .to_numpy()
            )

            # Keep fixed colors when a cluster is masked (instead of Dash recomputing colors (which is confusing))
            unique_clusters = sorted(df_labels_all["cluster"].unique())
            if len(unique_clusters) < 12:
                all_categories = [str(c) for c in unique_clusters]
        else:
            # Clinical mode : possible categories for the coloring BEFORE FILTERING
            all_categories = sorted(self.data.df[coloring].astype(str).unique())

        X_2d = self.compute_2D(df_filtered, dr_algo, dr_params)
        color_values = self.get_coloring_values(df_filtered, labels, coloring)

        return X_2d, color_values, coloring, df_filtered["patient_id"].to_numpy(), all_categories

    
        