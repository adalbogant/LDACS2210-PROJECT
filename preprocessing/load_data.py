from impute_missing_data import write_imputed_data
from pca_precomputation_analysis import write_pca
from tsne_precomputation import write_tsne

if __name__ == "__main__":
    write_imputed_data("data/METABRIC.csv", "data/METABRIC_imputed.csv")
    write_pca()
    write_tsne()
    