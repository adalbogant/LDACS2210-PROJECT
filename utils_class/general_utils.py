import plotly.express as px

class GeneralUtils():
    # General utils
    def __init__(self):
        self.categorical_palette = ["#0072B2", "#E69F00", "#009E73", 
                                        "#F0E442", "#56B4E9", "#D55E00",
                                        "#CC79A7", "#000000", "#999999", # Okabe - Ito : color-blind friendly color-palette (https://vizcept.com/blog/okabe-ito-palette-guide)
                                        "#332288", "#004D40"]      # Extension (two colors) because one category has 11 possible values ; checked with https://davidmathlogic.com/colorblind/#%23000000-%23E69F00-%2356B4E9-%23009E73-%23F0E442-%230072B2-%23D55E00-%23CC79A7-%23999999-%23332288-%23004D40
        self.sequential_palette = px.colors.sequential.Oranges
        self.diverging_palette = ["#4A7BB7","#98CAE1", "#EAECCC","#FEDA88","#F67E4B","#A50026",]     # orange - blue for color-blindness

        # Name in the code : display name
        self.available_clusterings = {
            "kmeans": "KMeans",
            "hierarchical" : "Hierarchical",
            "dbscan": "DBSCAN"
        }
        # TODO : add t-SNE once implemented
        self.available_dr = {
            "pca": "PCA",
            "tsne": "t-SNE",
        }

        self.available_linkages = {
            "ward": "Ward",     # !! Ward => euclidean metric
            "complete": "Complete",
            "average": "Average",
            "single": "Single"
        }

        self.dbscan_metrics = {
            "euclidean": "Euclidean",
            "manhattan": "Manhattan",
        }

        self.hierarchical_metrics = {
            "euclidean": "Euclidean",
            "manhattan": "Manhattan",
        }

        self.tsne_precomputed_perplexity = [
            5.0,
            10.0,
            20.0,
            30.0,
            40.0,
            50.0
        ]