import numpy as np
import pandas as pd
import plotly.graph_objects as go
from pathlib import Path
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler

from utils_class.data_utils import DataUtils

# To analyze the explained variance based on the number of components -> run with 
# python -m preprocessing.pca_precomputation_analysis 
# in root directory

OUT_DIR = Path("data/pca")
THRESHOLDS = [0.30, 0.50, 0.70, 0.80, 0.90, 0.95]   # Thresholds for explained variance


def fit_pca(df, df_zscores_columns):
    # PCA on zscores ; all components
    # Returns (pca, zscores_df, variance_df)

    zcols = list(df_zscores_columns)
    X = df[zcols].to_numpy(dtype=float)
    X = StandardScaler().fit_transform(X)       # In practice, the mRNA z-scores are already really close to being standard (by definition)

    pca = PCA()
    zscores_reduce = pca.fit_transform(X)

    pc_names = [f"PC{i+1}" for i in range(zscores_reduce.shape[1])]
    scores_df = pd.DataFrame(zscores_reduce, columns=pc_names)
    scores_df.insert(0, "patient_id", df["patient_id"])        # Add patient ID column to be able to "merge" it with clinical features later

    var_df = pd.DataFrame({
        "component": np.arange(1, len(pc_names) + 1),
        "explained_variance_ratio": pca.explained_variance_ratio_,
        "cumulative_ratio": np.cumsum(pca.explained_variance_ratio_),
    })
    return pca, scores_df, var_df


def n_components_for(var_df: pd.DataFrame, threshold: float) -> int:
    # Number of components necessary to have a certain explained variance ratio
    return int(np.searchsorted(var_df["cumulative_ratio"].to_numpy(), threshold) + 1)


def plot_explained_variance(var_df: pd.DataFrame, thresholds=THRESHOLDS, max_pc=100):
    d = var_df.head(max_pc)
    fig = go.Figure()
    fig.add_bar(x=d["component"], y=d["explained_variance_ratio"],
                name="Variance per component", opacity=0.6)
    fig.add_scatter(x=d["component"], y=d["cumulative_ratio"], mode="lines+markers",
                    name="Cumulative variance ratio", yaxis="y2")

    for t in thresholds:
        k = n_components_for(var_df, t)
        fig.add_hline(y=t, line_dash="dot", line_color="grey", yref="y2",
                      annotation_text=f"{t:.0%} → {k} PC", annotation_position="bottom right")

    fig.update_layout(
        title="Explained variance ratio with respect to the number of component",
        xaxis_title="Number of components",
        yaxis=dict(title="Explained variance", tickformat=".0%"),
        yaxis2=dict(title="Cumulative variance ratio", overlaying="y", side="right",
                    range=[0, 1.02], tickformat=".0%"),
        legend=dict(x=0.6, y=0.3),
    )
    return fig


def save_all(df, df_zscores_columns, output_zscores_filepath="data/pca/METABRIC_pca_zcores_all.csv", 
            output_variance_filepath="data/pca/METABRIC_pca_zscores_variance.csv"):
    pca, scores_df, var_df = fit_pca(df, df_zscores_columns)

    Path(output_zscores_filepath).parent.mkdir(parents=True, exist_ok=True)
    Path(output_variance_filepath).parent.mkdir(parents=True, exist_ok=True)

    scores_df.to_csv(output_zscores_filepath, index=False)
    var_df.to_csv(output_variance_filepath, index=False)
    return pca, scores_df, var_df

def write_pca(output_zscores_filepath="data/pca/METABRIC_pca_zcores_all.csv", 
            output_variance_filepath="data/pca/METABRIC_pca_zscores_variance.csv"):
    data = DataUtils()
    pca, scores_df, var_df = save_all(data.df, data.df_zscores, output_zscores_filepath, output_variance_filepath)


if __name__ == "__main__":
    data = DataUtils()
    pca, scores_df, var_df = save_all(data.df, data.df_zscores)

    for t in THRESHOLDS:
        print(f"{t:.1%} of variance --> {n_components_for(var_df, t)} components")

    # Results : 30% of explained variance -> 7 components
    #           50% of explained variance -> 33 components
    #           70% of explained variance -> 104 components
    #           90% of explained variance -> 249 components
    # All for 489 initial dimensions

    print(pca.components_)

    plot_explained_variance(var_df).show()
