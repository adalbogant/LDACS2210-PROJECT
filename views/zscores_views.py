from dash import html, dcc
import plotly.express as px
import textwrap

from utils_class.data_utils import DataUtils
from utils_class.layout_utils import LayoutUtils
from utils_class.general_utils import GeneralUtils

class ClusteringFigures():
    def __init__(self, data_utils:DataUtils, general_utils:GeneralUtils=None):
        self.data = data_utils
        self.general = GeneralUtils() if general_utils is None else general_utils

    def fig_scatter_2d(self, X_2d, color_values, color_label, xaxis_title="x", yaxis_title="y", title=None):

        # Wrap legend title
        label_legend = self.data.display_names.get(color_label, color_label)
        label_legend = "<br>".join(textwrap.wrap(label_legend, width=30))

        if color_label == "cluster" and len(set(color_values)) < 12:        # Transform the cluster to categorical variable only if not too much cluster
            color_values = color_values.astype(str)

        figure = px.scatter(x=X_2d[:, 0], y=X_2d[:, 1], color=color_values, 
                            color_discrete_sequence=self.general.categorical_palette,
                            color_continuous_scale=self.general.sequential_palette)

        # Wrap legend labels (otherwise, the graph would be super squished)
        figure.for_each_trace(
            lambda trace: trace.update(
                name="<br>".join(textwrap.wrap(str(trace.name), width=20))
            )
        )

        figure.update_layout(
            xaxis_title=xaxis_title,
            yaxis_title=yaxis_title,
            title=title,
            legend_title_text=label_legend,
            coloraxis_colorbar_title_text = color_label
        )

        return figure

class ClusteringVisualisation():
    def __init__(self, data_utils:DataUtils, general_utils:GeneralUtils=None):
        self.general = GeneralUtils() if general_utils is None else general_utils
        self.data = data_utils
        self.layout = LayoutUtils(data_utils)
        self.figure_maker = ClusteringFigures(data_utils)

    def layout_controls_zscores(self, side="left", coloring_labels=None, display_names=None):
        # TODO : add "help" strings ?
        coloring_labels = self.data.clinical_categorical_attr if coloring_labels is None else coloring_labels
        display_names = self.data.display_names if display_names is None else display_names

        return html.Div(
            className="clustering-controls",

            children=[
                # Coloring
                html.Div(
                    id=f"coloring-label-container-{side}",
                    children=[
                        self.layout.layout_dropdown(
                            id=f"coloring-label-{side}",
                            options_list=coloring_labels,
                            display_names=display_names,
                            dropdown_title="Coloring labels"
                        )
                    ],
                ),

                # Clustering checkbox + method + pre-clustering pca explained variance
                html.Div(
                    className="clustering-selection-row",
                    children=[

                        self.layout.layout_checkbox(
                            id=f"clustering-enabled-{side}",
                            label="Clustering ?",
                        ),

                        html.Div(
                            id=f"clustering-method-container-{side}",
                            className="clustering-method-container",
                            children=[
                                self.layout.layout_radio(
                                    id=f"clustering-method-{side}",
                                    options=list(self.general.available_clusterings),
                                    display_names=self.general.available_clusterings,
                                    inline=True,
                                )
                            ],
                            style={"display": "none"},
                        ),

                        html.Div(
                            id=f"pre-clustering-pca-container-{side}",
                            className="pre-clustering-pca-container",
                            children=[
                                # PCA explained variance for pre-clustering dimension reduction
                                self.layout.layout_slider(
                                    id=f"pca-variance-{side}",
                                    title="Pre-clustering PCA explained variance",
                                    min_value=1,    # 0 causes a crash (because nothing to work on)
                                    max_value=100,
                                    init_value=50,
                                    step=1,
                                    marks={
                                        1: "1%",
                                        25: "25%",
                                        50: "50%",
                                        75: "75%",
                                        100: "100%"
                                    }
                                ),
                            ],
                            style={"display": "none"},
                        ),
                    ]
                ),

                # Clustering parameters
                html.Div(
                    className="clustering-parameters",
                    children=[

                        # KMeans
                        html.Div(
                            id=f"kmeans-parameters-{side}",
                            className="clustering-parameter-group",
                            children=[
                                self.layout.layout_numeric_input(
                                    id=f"kmeans-n-clusters-{side}",
                                    title="Number of clusters",
                                    init_value=3,
                                    min_value=2,
                                    max_value=11,
                                    step=1,
                                )
                            ],
                            style={"display": "none"},
                        ),

                        # DBSCAN
                        html.Div(
                            id=f"dbscan-parameters-{side}",
                            className="clustering-parameter-group",
                            children=[
                                self.layout.layout_slider(
                                    id=f"dbscan-epsilon-{side}",
                                    title="Epsilon (eps)",
                                    min_value=0.1,
                                    max_value=5,
                                    init_value=0.5,
                                    step=0.1,
                                ),

                                self.layout.layout_dropdown(
                                    id=f"dbscan-metric-{side}",
                                    options_list=list(self.general.dbscan_metrics),
                                    display_names=self.general.dbscan_metrics,
                                    dropdown_title="Metric",
                                ),

                                self.layout.layout_numeric_input(
                                    id=f"dbscan-min-points-{side}",
                                    title="Min points",
                                    init_value=5,
                                    min_value=1,
                                    step=1,
                                ),
                            ],
                            style={"display": "none"},
                        ),

                        # Hierarchical
                        html.Div(
                            id=f"hierarchical-parameters-{side}",
                            className="clustering-parameter-group",
                            children=[
                                self.layout.layout_dropdown(
                                    id=f"hierarchical-linkage-{side}",
                                    options_list=list(self.general.available_linkages),
                                    display_names=self.general.available_linkages,
                                    dropdown_title="Linkage",
                                ),

                                self.layout.layout_numeric_input(
                                    id=f"hierarchical-cutoff-{side}",
                                    title="Cutoff value",
                                    init_value=5.0,
                                    min_value=0,
                                    step=0.1,
                                ),

                                self.layout.layout_dropdown(
                                    id=f"hierarchical-metric-{side}",
                                    options_list=list(self.general.hierarchical_metrics),
                                    display_names=self.general.hierarchical_metrics,
                                    dropdown_title="Metric",
                                ),
                            ],
                            style={"display": "none"},
                        ),
                    ]
                ),

                # Dimensionality reduction
                html.Div(
                    className="dimensionality-reduction-controls",
                    children=[
                        html.Label("Dimensionality Reduction algorithm", className="control-label"),

                        self.layout.layout_radio(
                            id=f"dr-algorithm-{side}",
                            options=list(self.general.available_dr),
                            display_names=self.general.available_dr,
                            inline=True,
                        ),
                    ]
                ),
                # Perplexity parameter for t-SNE
                html.Div(
                    id=f"tsne-perplexity-container-{side}",
                    className="pre-clustering-pca-container",       # TODO : maybe bad call but i think it has the same behaviour actually
                    children=[
                        self.layout.layout_slider(
                            id=f"tsne-perplexity-{side}",
                            title="Perplexity",
                            min_value=0.5,
                            max_value=50,
                            init_value=30,
                            step=0.5,
                            marks={number: str(number) for number in self.general.tsne_precomputed_perplexity}
                        ),
                    ],
                    style={"display": "none"},
                )
            ]
        )


    def layout_scatter_2d(self, figure_id, side="left", title="mRNA z-scores"):
        return html.Div(
                    className="visualization-card",
                    children=[
                        html.H3(title, id=f"scatterplot-title-{side}"),
                        self.layout_controls_zscores(side=side),
                        dcc.Graph(
                            id=figure_id,
                            figure={}
                        ),
                    ]
                )

    def layout_2_scatter_2D(self, figure_id_left, figure_id_right, title_left="mRNA z-scores", title_right="mRNA z-scores"):
        return html.Div(
            className="visualization-pair",
            children=[
                self.layout_scatter_2d(figure_id_left, side="left", title=title_left),
                self.layout_scatter_2d(figure_id_right, side="right", title=title_right)
            ]
        )


