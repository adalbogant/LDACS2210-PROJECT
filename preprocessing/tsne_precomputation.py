import pandas as pd
from pathlib import Path
from sklearn.manifold import TSNE

from utils_class.data_utils import DataUtils
from utils_class.general_utils import GeneralUtils

# To analyze the explained variance based on the number of components -> run with 
# python -m preprocessing.pca_precomputation_analysis 
# in root directory

OUT_DIR = Path("data/tsne")

def fit_tsne(df, df_zscores_columns, perplexity):
    # Apply t-SNE to the columns df_zscores_columns of the dataframe df
    # Return (tsne, zscores_df) 
    # zscores_df has the patient_id columns + the two components

    zcols = list(df_zscores_columns)
    X = df[zcols].to_numpy(dtype=float)

    tsne = TSNE(perplexity=perplexity)
    zscores_reduced = tsne.fit_transform(X)

    reduced_col_names = ["component_1", "component_2"]
    scores_df = pd.DataFrame(zscores_reduced, columns=reduced_col_names)
    scores_df.insert(0, "patient_id", df["patient_id"])

    return tsne, scores_df


def save_all(df, df_zscores_columns, perplexity=30.0):
    output_zscores_filepath = f"data/tsne/METABRIC_tsne_zscores_perplexity{str(perplexity).split(".")[0]}_{str(perplexity).split(".")[1]}.csv"
    tsne, scores_df = fit_tsne(df, df_zscores_columns, perplexity)

    Path(output_zscores_filepath).parent.mkdir(parents=True, exist_ok=True)

    scores_df.to_csv(output_zscores_filepath, index=False)
    return tsne, scores_df

def write_tsne():
    general = GeneralUtils()
    data = DataUtils(general_utils=general)
    for perplexity in general.tsne_precomputed_perplexity:
        _, _ = save_all(data.df, data.df_zscores, perplexity)


if __name__ == "__main__":
    general = GeneralUtils()
    data = DataUtils(general_utils=general)
    for perplexity in general.tsne_precomputed_perplexity:
        _, _ = save_all(data.df, data.df_zscores, perplexity)
