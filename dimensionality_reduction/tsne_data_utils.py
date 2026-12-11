import pandas as pd
from sklearn.manifold import TSNE
from preprocessing.tsne_precomputation import write_tsne
from utils_class.data_utils import DataUtils
from utils_class.general_utils import GeneralUtils

class TSNEUtils():
    def __init__(self, data_utils: DataUtils, general_utils:GeneralUtils=None):
        self.data = data_utils
        self.general = GeneralUtils() if general_utils is None else general_utils

    
    def get_matrix_2d_zscores(self, df_filtered, perplexity):
        # 1. Compute t-SNE reduction
        if perplexity in self.general.tsne_precomputed_perplexity:
            if int(perplexity) == perplexity:
                try:
                    df_reduced_zscores = pd.read_csv(f"data/tsne/METABRIC_tsne_zscores_perplexity{str(perplexity).split(".")[0]}_0.csv")
                except FileNotFoundError:
                    write_tsne()
                    df_reduced_zscores = pd.read_csv(f"data/tsne/METABRIC_tsne_zscores_perplexity{str(perplexity).split(".")[0]}_0.csv")
            else:
                df_reduced_zscores = pd.read_csv(f"data/tsne/METABRIC_tsne_zscores_perplexity{str(perplexity).split(".")[0]}_{str(perplexity).split(".")[1]}.csv")
        else:
            tsne = TSNE(perplexity=perplexity)
            X = self.data.df[list(self.data.df_zscores)].to_numpy(dtype=float)

            zscores_reduced = tsne.fit_transform(X)
            reduced_col_names = ["component_1", "component_2"]
            df_reduced_zscores = pd.DataFrame(zscores_reduced, columns=reduced_col_names)
            df_reduced_zscores.insert(0, "patient_id", self.data.df["patient_id"])

        # 2. Filter the obtained result
        # Remove patients that are not in the filtered dataset
        # Filtered dataset left because we want the same order
        df_pca_filtered = df_filtered[["patient_id"]].merge(
            df_reduced_zscores,
            on="patient_id",
            how="left",
            validate="one_to_one", 
            sort=False
        ) 

        # 3. Make it a matrix
        return df_pca_filtered[["component_1", "component_2"]].to_numpy()