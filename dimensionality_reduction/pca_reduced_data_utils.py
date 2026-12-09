import pandas as pd
import numpy as np
from preprocessing.pca_precomputation_analysis import save_all
from utils_class.data_utils import DataUtils

class PCAReducedDataUtils():
    # Used for clustering (preprocessing) and for visualisation (with get_2d())
    def __init__(self, data_utils:DataUtils, explained_variance=0.50,
                 FILEPATH_PCA="data/pca/METABRIC_pca_zcores_all.csv",
                 FILEPATH_PCA_VAR = "data/pca/METABRIC_pca_zscores_variance.csv"):
        if not 0 < explained_variance <= 1:
            raise ValueError("Explained variance must be in ]0, 1].")
        self.data = data_utils
        # 30.0% of variance --> 7 components
        # 50.0% of variance --> 33 components => Hence the chosen default
        # 70.0% of variance --> 104 components
        # 80.0% of variance --> 161 components
        # 90.0% of variance --> 249 components
        # 95.0% of variance --> 322 components
        # df_reduced_zscores = only the PC for the PCA applied to zscores
        try:
            self.df_reduced_zscores = pd.read_csv(FILEPATH_PCA, low_memory=False)
            self.df_reduced_variance = pd.read_csv(FILEPATH_PCA_VAR, low_memory=False)
        except FileNotFoundError:
            save_all(self.data.df, self.data.df_zscores, FILEPATH_PCA)
            self.df_reduced_zscores = pd.read_csv(FILEPATH_PCA, low_memory=False)
            self.df_reduced_variance = pd.read_csv(FILEPATH_PCA_VAR, low_memory=False)

        self.explained_variance = explained_variance
        self.n_components = self.get_nb_components()
        self.pc_columns_names = [f"PC{i+1}" for i in range(self.n_components)]
        self.df_with_reduced_zscores = self.build_frankenstein_reduced_zscores()

        # Dataframe and matrix to give to clustering algorithms (corresponds to the reduced zscores)
        self.df_clustering = self.df_reduced_zscores[self.pc_columns_names]
        self.X_clustering = self.df_clustering.to_numpy()

        # 

    def get_nb_components(self):
        cumulative = self.df_reduced_variance["cumulative_ratio"].to_numpy()

        # searchsorted : find index where we would insert a data to remain sorted
        # + 1 because the index begins at 0 and we want component from 1
        # left means : cumulative[i-1] < explained_var <= cumulative[i]
        return int(np.searchsorted(cumulative, self.explained_variance, side="left") + 1)

    
    def build_frankenstein_reduced_zscores(self):
        reduced = self.df_reduced_zscores[["patient_id"] + self.pc_columns_names]  # Select the relevant columns

        original = self.data.df.drop(columns=self.data.df_zscores)

        # Merge clinical/mutation data with PCA zscores
        return original.merge(reduced,
            on="patient_id",
            how="inner",
            validate="one_to_one",
            sort=False
        )

    def get_df_xd_zscores(self, n_components=2):
        # Returns a df with the columns : patient_id (in case we need to align with another dataset later), PC1, PC2...PCn_components
        # Will be used for 2D but it costs nothing to make it generic

        return self.df_reduced_zscores[["patient_id"] + [f"PC{i+1}" for i in range(n_components)]]

    def get_matrix_xd_zcores(self, n_components=2):
        # Returns a matrix (without column names) with the wanted components
        return self.get_df_xd_zscores(n_components)[[f"PC{i+1}" for i in range(n_components)]].to_numpy()
