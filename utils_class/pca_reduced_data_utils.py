import pandas as pd
import numpy as np
from preprocessing.pca_precomputation_analysis import save_all
from utils_class.data_utils import DataUtils

class PCAReducedDataUtils(DataUtils):
    # This class is used for later clustering; not for direct visualisation!
    def __init__(self, explained_variance=0.50,FILEPATH="data/METABRIC.csv", 
                 FILEPATH_IMPUTED="data/METABRIC_imputed.csv", 
                 FILEPATH_PCA="data/pca/METABRIC_pca_zcores_all.csv",
                 FILEPATH_PCA_VAR = "data/pca/METABRIC_pca_zscores_variance.csv"):
        if not 0 < self.explained_variance <= 1:
            raise ValueError("Explained variance must be in ]0, 1].")
        # 30.0% of variance --> 7 components
        # 50.0% of variance --> 33 components => Hence the chosen default
        # 70.0% of variance --> 104 components
        # 80.0% of variance --> 161 components
        # 90.0% of variance --> 249 components
        # 95.0% of variance --> 322 components
        super().__init__(FILEPATH, FILEPATH_IMPUTED)

        try:
            self.df_reduced_zscores = pd.read_csv(FILEPATH_PCA, low_memory=False)
            self.df_reduced_variance = pd.read_csv(FILEPATH_PCA_VAR, low_memory=False)
        except FileNotFoundError:
            save_all(self.df, self.df_zscores, FILEPATH_PCA)
            self.df_reduced_zscores = pd.read_csv(FILEPATH_PCA, low_memory=False)
            self.df_reduced_variance = pd.read_csv(FILEPATH_PCA_VAR, low_memory=False)

        self.explained_variance = explained_variance
        self.n_components = self.get_nb_components()
        self.pc_columns_names = [f"PC{i+1}" for i in range(self.n_components)]
        self.df_with_reduced_zscores = self.build_frankenstein_reduced_zscores()

        # Dataframe and matrix to give to clustering algorithms (corresponds to the reduced zscores)
        self.df_clustering = self.df_reduced_zscores[self.pc_columns_names]
        self.X_clustering = self.df_clustering.to_numpy()

    def get_nb_components(self):
        cumulative = self.df_reduced_variance["cumulative_ratio"].to_numpy()

        # searchsorted : find index where we would insert a data to remain sorted
        # + 1 because the index begins at 0 and we want component from 1
        # left means : cumulative[i-1] < explained_var <= cumulative[i]
        return int(np.searchsorted(cumulative, self.explained_variance, side="left") + 1)

    
    def build_frankenstein_reduced_zscores(self):
        reduced = self.df_reduced_zscores[["patient_id"] + self.pc_columns_names]  # Select the relevant columns

        original = self.df.drop(columns=self.df_zscores)

        # Merge clinical/mutation data with PCA zscores
        return original.merge(reduced,
            on="patient_id",
            how="inner",
            validate="one_to_one",
            sort=False
        )