import pandas as pd
import numpy as np
from preprocessing.pca_precomputation_analysis import save_all
from utils_class.data_utils import DataUtils

class PCAReducedDataUtils():
    # Used for clustering (preprocessing) and for visualisation (with get_2d())
    def __init__(self, data_utils:DataUtils,
                 FILEPATH_PCA="data/pca/METABRIC_pca_zcores_all.csv",
                 FILEPATH_PCA_VAR = "data/pca/METABRIC_pca_zscores_variance.csv"):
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

    # ---------- HELPERS --------------
    def get_nb_components(self, explained_var):
        """Get number of components necessary to achieve a explained_variance cumulative ratio"""
        if explained_var == 1:
            return len(self.df_reduced_zscores.columns) - 1     # -1 for "patient_id"
        cumulative = self.df_reduced_variance["cumulative_ratio"].to_numpy()

        # searchsorted : find index where we would insert a data to remain sorted
        # + 1 because the index begins at 0 and we want component from 1
        # left means : cumulative[i-1] < explained_var <= cumulative[i]
        return int(np.searchsorted(cumulative, explained_var, side="left") + 1)


    def get_list_column_name(self, explained_var=0.5):
        """
            For a explained_variance, return the name of the columns for that number of components
            E.g. let's say 30 components are necessary for 0.5 explained variance ratio. The function returns ["PC1", "PC2" ... "PC30"]
        """
        if not 0 < explained_var <= 1:
            raise ValueError("Explained variance must be in ]0, 1].")
        n_components = self.get_nb_components(explained_var)
        return ["patient_id"] + [f"PC{i+1}" for i in range(n_components)]


    def build_frankenstein_reduced_zscores(self, pc_columns_names):
        """
            From the dataframe df_reduced_zscores with columns patient_id, PC1, PC2...PC(dimension mRNA).
            Return the original dataframe (with the clinical attributes and mutations), but the mRNA columns are replaced by
            reduced ones (the number of components to keep is given by pc_columns_names, which is the name of the columns to keep)
        """
        reduced = self.df_reduced_zscores[["patient_id"] + pc_columns_names]  # Select the relevant columns

        original = self.data.df.drop(columns=self.data.df_zscores)

        # Merge clinical/mutation data with PCA zscores
        return original.merge(reduced,
            on="patient_id",
            how="inner",
            validate="one_to_one",
            sort=False
        )

    # ----------- DATAFRAMES -------------------
    def get_df_reduced_zscores(self, explained_variance=0.5):
            """
                Return a dataframe with columns patient_id + number of principal components to explain explained_variance ratio
                for mRNA z-scores reduced by PCA
            """
            # Dataframe containing : patient_id column and the columns for as much component as needed to have explained_variance cumulative explained variance ratio
            if not 0 < explained_variance <= 1:
                raise ValueError("Explained variance must be in ]0, 1].")
            pc_columns_names = self.get_list_column_name(explained_variance)
            return self.df_reduced_zscores[pc_columns_names]


    def get_df_with_reduced_zscores(self, explained_variance=0.5):
        """Return the original dataframe where the mRNA z-scores have been reduced via PCA to attain a explained variance ratio of explained_variance"""
        pc_columns_names = self.get_list_column_name(explained_variance)
        return self.build_frankenstein_reduced_zscores(pc_columns_names)

    def get_matrix_xd_zscores_explained_var(self, explained_var=0.5):
        """
            Return a matrix (without column names) with the wanted components to explain the chosen part of variance
            => Used for clustering (pre-reduction)
        """
        n_components = self.get_nb_components(explained_var)
        return self.get_df_reduced_zscores(explained_var)[[f"PC{i+1}" for i in range(n_components)]].to_numpy()

    def get_df_xd_zscores(self, n_components=2):
        """
            Return a dataframe with columns patient_id + number of principal components n_components
            for mRNA z-scores reduced by PCA
        """
        # df_reduced_zscores : the dataframe with the patient ID and aaaall the PCs
        # Returns a df with the columns : patient_id (in case we need to align with another dataset later), PC1, PC2...PCn_components
        # Will be used for 2D but it costs nothing to make it generic

        return self.df_reduced_zscores[["patient_id"] + [f"PC{i+1}" for i in range(n_components)]]


    def get_matrix_xd_zscores(self, n_components=2):
        """
            Return a matrix (without column names) with the wanted number of components n_components
        """
        # Returns a matrix (without column names) with the wanted components
        return self.get_df_xd_zscores(n_components)[[f"PC{i+1}" for i in range(n_components)]].to_numpy()

    def get_matrix_2d_zscores(self, df_filtered):
        """
            Return a matrix (without column names) with 2 components.
            The filtered dataframe is used to remove patients (based on patients id)
            => Used for Visualisation
        """
        df_reduced_zscores = self.get_df_xd_zscores(n_components=2)     # For all patients : patient_id + reduced mRNA z-scores
        # Remove patients that are not in the filtered dataset
        # Filtered dataset left because we want the same order
        df_pca_filtered = df_filtered[["patient_id"]].merge(
            df_reduced_zscores,
            on="patient_id",
            how="left",
            validate="one_to_one", 
            sort=False
        )
        return df_pca_filtered[["PC1", "PC2"]].to_numpy()