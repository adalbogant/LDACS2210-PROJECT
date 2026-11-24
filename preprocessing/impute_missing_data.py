import pandas as pd

IMPUT_MODE_TO_COLUMNS = [
    "type_of_breast_surgery",
    "cancer_type_detailed",
    "cellularity",
    "er_status_measured_by_ihc",
    "neoplasm_histologic_grade",
    "tumor_other_histologic_subtype",
    "oncotree_code"]

UNKNOWN_COLS = [
    "primary_tumor_laterality",
    "3-gene_classifier_subtype",
    "tumor_stage"]

def impute_mutation_count(df: pd.DataFrame) -> None:
    # Only fill NaN values, the existing ones are correct.
    df["mutation_count"] = df["mutation_count"].fillna(0)
    
    
def impute_mode_over_columns(df: pd.DataFrame, columns: list[str]) -> None:
    mode = df.mode()
    
    for col in columns:
        df[col] = df[col].fillna(mode[col][0])
    
        
def impute_tumor_size(df: pd.DataFrame) -> None:
    median_ = df.median(numeric_only=True)["tumor_size"]
    df["tumor_size"] = df["tumor_size"].fillna(median_)


def fill_unknown_columns(df: pd.DataFrame, columns: list[str]) -> None:
    for col in columns:
        df[col] = df[col].astype("object").fillna("Unknown")
    
    
def drop_outcome_data(df: pd.DataFrame) -> pd.DataFrame:
    return df.dropna(subset=["death_from_cancer"])
        
"""
    Return a dataframe containing the imputed values
"""
def load_imputed_data(filepath: str, display_logs=None) -> pd.DataFrame:
    df = pd.read_csv(filepath, low_memory=False)
    
    if display_logs:
        print(f"Size : {len(df)} - Missing values : {df.isnull().sum().sum()}")
    
    impute_mutation_count(df)
    impute_mode_over_columns(df, IMPUT_MODE_TO_COLUMNS)
    impute_tumor_size(df)
    fill_unknown_columns(df, UNKNOWN_COLS)
    df = drop_outcome_data(df)
    
    if display_logs:
        print(f"Size : {len(df)} - Missing values : {df.isnull().sum().sum()}")

    return df

"""
    Write CSV file with name filepath_out containing the data in filepath_in with imputations
"""
def write_imputed_data(filepath_in: str, filepath_out: str):
    df_imputed = load_imputed_data(filepath_in)

    df_imputed.to_csv(filepath_out, index=False)