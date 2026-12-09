import pandas as pd
import plotly.express as px
from preprocessing.impute_missing_data import write_imputed_data

class DataUtils():
    def __init__(self, FILEPATH="data/METABRIC.csv", FILEPATH_IMPUTED="data/METABRIC_imputed.csv"):
        # df : imputed dataset (complete)
        try:
            self.df = pd.read_csv(FILEPATH_IMPUTED, low_memory=False)
        except FileNotFoundError:
            write_imputed_data(FILEPATH, FILEPATH_IMPUTED)
            self.df = pd.read_csv(FILEPATH_IMPUTED)
        self.df = self.df.copy() # To avoid warnings about fragmentation

        # Last column number (exclusive) for the type of attributes (clinical, zscores, gene mutations)
        # e.g. df.columns[last_clinical:last_zscores] gives the column names for the zscores
        self.df_last_clinical = 31
        self.df_last_zscores = 520

        # Columns names for each type
        self.type_data_names = ["Clinical attributes", "mRNA z-scores", "Gene mutations"]
        self.df_clinical_attributes= self.df.columns[:self.df_last_clinical]
        self.df_zscores = self.df.columns[self.df_last_clinical:self.df_last_zscores]
        self.df_genes = self.df.columns[self.df_last_zscores:]
        self.df_type_data_dict = {"Clinical attributes": self.df_clinical_attributes,
                                  "mRNA z-scores": self.df_zscores,
                                  "Gene mutations": self.df_genes}

        # For clinical attributes : categorical and numerical columns
        self.clinical_categorical_attr = [
            "type_of_breast_surgery",
            "cancer_type",
            "cancer_type_detailed",
            "cellularity",
            "chemotherapy",
            "pam50_+_claudin-low_subtype",
            "cohort",
            "er_status_measured_by_ihc",
            "er_status",
            "neoplasm_histologic_grade",    # Labelled by a number, but categorical nonetheless (Grade 1 -> 2 != Grade 2 -> 3)
            "her2_status_measured_by_snp6",
            "her2_status",
            "tumor_other_histologic_subtype",
            "hormone_therapy",
            "inferred_menopausal_state",
            "integrative_cluster",
            "primary_tumor_laterality",
            "oncotree_code",
            "overall_survival",
            "pr_status",
            "radio_therapy",
            "3-gene_classifier_subtype",
            "tumor_stage",
            "death_from_cancer"
        ]
        self.clinical_numerical_attr = [
            "patient_id",   # TODO : maybe remove, it is not relevant
            "age_at_diagnosis",
            "lymph_nodes_examined_positive",
            "mutation_count",
            "nottingham_prognostic_index",
            "overall_survival_months",
            "tumor_size",
        ]

        self.df_extended_npi_groups = self.df.copy()
        self.df_extended_npi_groups["npi_group"] = self.df["nottingham_prognostic_index"].apply(self.npi_grouping)
        self.df_extended_npi_groups["overall_survival_years"] = self.df["overall_survival_months"] / 12
        self.df_extended_clinical_categorical_attr = self.clinical_categorical_attr + ["npi_group"]
        self.df_extended_clinical_numerical_attr = self.clinical_numerical_attr + ["overall_survival_years"]

        self.categorical_palette = ["#0072B2", "#E69F00", "#009E73", 
                                        "#F0E442", "#56B4E9", "#D55E00",
                                        "#CC79A7", "#000000", "#999999", # Okabe - Ito : color-blind friendly color-palette (https://vizcept.com/blog/okabe-ito-palette-guide)
                                        "#332288", "#004D40"]      # Extension (two colors) because one category has 11 possible values ; checked with https://davidmathlogic.com/colorblind/#%23000000-%23E69F00-%2356B4E9-%23009E73-%23F0E442-%230072B2-%23D55E00-%23CC79A7-%23999999-%23332288-%23004D40
        self.sequential_palette = px.colors.sequential.Oranges
        self.diverging_palette = ["#4A7BB7","#98CAE1", "#EAECCC","#FEDA88","#F67E4B","#A50026",]     # orange - blue for color-blindness

        self.display_names = self.column_name_display_name()

    # Return, for a column name of the dataset (clinical attributes only), if it is categorical or numerical
    def get_clinical_attribute_clinical_numerical(self, column_name):
        if column_name in self.clinical_categorical_attr:
            return "categorical"
        elif column_name in self.clinical_numerical_attr:
            return "numerical"
        else:
            return "neither"

    def get_variable_kind(self, type_attribute, column_name):
        if type_attribute == "Clinical attributes":
            return self.get_clinical_attribute_clinical_numerical(column_name)

        elif type_attribute == "mRNA z-scores":
            return "numerical"

        elif type_attribute == "Gene Mutations":
            return "categorical"

        raise ValueError(f"Unknown attribute type: {type_attribute}")

    def column_name_display_name(self):
        display_names = {col_name: col_name for col_name in self.df_extended_npi_groups.columns}

        for clinical_attribute in self.df_extended_clinical_categorical_attr + self.df_extended_clinical_numerical_attr:
            # Split on '_', join with ' ' and capitalize the first letter
            display_names[clinical_attribute] = (" ".join(clinical_attribute.split("_"))).capitalize()
        for gene_mut in self.df_genes:
            # Remove the suffix _mut to the gene
            display_names[gene_mut] = gene_mut.split("_")[0]

        return display_names

    # Define the thresholds to draw the different group of survival curves (found at https://link.springer.com/article/10.1007/s12253-008-9067-3)
    def npi_grouping(self, npi):
        if npi <= 2.4:
            return "Excellent (NPI < 2.4)"
        elif npi <= 3.4:
            return "Good (NPI < 3.4)"
        elif npi <= 4.4:
            return "Moderate I (NPI < 4.4)"
        elif npi <= 5.4:
            return "Moderate II (NPI < 5.4)"
        elif npi <= 6.4:
            return "Poor (NPI < 6.4)"
        return "Very Poor (NPI > 6.4)"

    def group_colors(self, column):
        categories = sorted(self.df_extended_npi_groups[column].unique(), key=str)
        if column == "npi_group":
            palette = self.diverging_palette
        else:
            # TODO : faire un vrai tri selon les colonnes
            palette = self.categorical_palette
        # TODO : differentiate between qualitative, sequential & diverging
        return {c: palette[i % len(palette)] for i, c in enumerate(categories)}
