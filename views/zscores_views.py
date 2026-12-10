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

        label_legend = self.data.display_names.get(color_label, color_label)
        label_legend = "<br>".join(textwrap.wrap(label_legend, width=30))

        figure = px.scatter(x=X_2d[:, 0], y=X_2d[:, 1], color=color_values, color_discrete_sequence=self.general.categorical_palette)

        figure.update_layout(
            xaxis_title=xaxis_title,
            yaxis_title=yaxis_title,
            title=title,
            legend_title_text=label_legend
        )

        return figure

class ClusteringVisualisation():
    def __init__(self, data_utils:DataUtils, general_utils:GeneralUtils=None):
        self.general = GeneralUtils() if general_utils is None else general_utils
        self.data = data_utils
        self.layout = LayoutUtils(data_utils)
        self.figure_maker = ClusteringFigures(data_utils)

    # TODO : designer les dropdowns sur le côté

    def layout_controls_zscores(self, coloring_labels=None, display_names=None):
        # TODO : add "help" strings ?
        coloring_labels = self.data.clinical_categorical_attr if coloring_labels is None else coloring_labels
        display_names = self.data.display_names if display_names is None else display_names

        return html.Div(
            className="clustering-controls",

            children=[

                # PCA explained variance
                # TODO : maybe limit between 1% and 99% and option all on the side?
                self.layout.layout_slider(
                    id="pca-variance",
                    title="Pre-clustering PCA explained variance",
                    min_value=0,
                    max_value=100,
                    init_value=50,
                    step=1,
                    marks={
                        0: "0%",
                        25: "25%",
                        50: "50%",
                        75: "75%",
                        100: "100%"
                    }
                ),

                # Clustering checkbox + method / coloring
                html.Div(
                    className="clustering-selection-row",
                    children=[

                        self.layout.layout_checkbox(
                            id="clustering-enabled",
                            label="Clustering ?",
                        ),

                        html.Div(
                            id="clustering-method-container",
                            className="clustering-method-container",
                            children=[
                                self.layout.layout_radio(
                                    id="clustering-method",
                                    options=list(self.general.available_clusterings),
                                    display_names=self.general.available_clusterings,
                                    inline=True,
                                )
                            ],
                            style={"display": "none"},
                        ),
                        html.Div(
                            id="coloring-label-container",
                            children=[
                                self.layout.layout_dropdown(
                                    id="coloring-label",
                                    options_list=coloring_labels,
                                    display_names=display_names,
                                    dropdown_title="Coloring labels"
                                )
                            ],
                        ),
                    ]
                ),

                # Clustering parameters
                html.Div(
                    className="clustering-parameters",
                    children=[

                        # KMeans
                        html.Div(
                            id="kmeans-parameters",
                            className="clustering-parameter-group",
                            children=[
                                self.layout.layout_numeric_input(
                                    id="kmeans-n-clusters",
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
                            id="dbscan-parameters",
                            className="clustering-parameter-group",
                            children=[
                                self.layout.layout_slider(
                                    id="dbscan-epsilon",
                                    title="Epsilon (eps)",
                                    min_value=0.1,
                                    max_value=5,
                                    init_value=0.5,
                                    step=0.1,
                                ),

                                self.layout.layout_dropdown(
                                    id="dbscan-metric",
                                    options_list=list(self.general.dbscan_metrics),
                                    display_names=self.general.dbscan_metrics,
                                    dropdown_title="Metric",
                                ),

                                self.layout.layout_numeric_input(
                                    id="dbscan-min-points",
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
                            id="hierarchical-parameters",
                            className="clustering-parameter-group",
                            children=[
                                self.layout.layout_dropdown(
                                    id="hierarchical-linkage",
                                    options_list=list(self.general.available_linkages),
                                    display_names=self.general.available_linkages,
                                    dropdown_title="Linkage",
                                ),

                                self.layout.layout_numeric_input(
                                    id="hierarchical-cutoff",
                                    title="Cutoff value",
                                    init_value=5.0,
                                    min_value=0,
                                    step=0.1,
                                ),

                                self.layout.layout_dropdown(
                                    id="hierarchical-metric",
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
                            id="dr-algorithm",
                            options=list(self.general.available_dr),
                            display_names=self.general.available_dr,
                            inline=True,
                        ),
                    ]
                ),
            ]
        )

    # TODO : remove this function, the parameters have to go
    def layout_scatter_2d(self, figure_id, X_2d, color_values, color_label, xaxis_title="x", yaxis_title="y", title=None):
        return html.Div(
                    className="visualization-card wide-card",
                    children=[
                        html.H3(title),
                        html.Div(
                            children=[self.layout.layout_dropdown("underlaying-variance-dropdown", [0.3, 0.5, 0.7], init_value=0.5),
                            "TODO : insert dropdowns"
                            ]
                        ),
                        dcc.Graph(
                            id=figure_id,
                            figure=self.figure_maker.fig_scatter_2d(X_2d, color_values, color_label, xaxis_title, yaxis_title, title)
                        ),
                    ]
                )

    def layout_scatter_2d(self, figure_id, title="mRNA z-scores"):
        return html.Div(
                    className="visualization-card wide-card",
                    children=[
                        html.H3(title),
                        self.layout_controls_zscores(),
                        dcc.Graph(
                            id=figure_id,
                            figure={}
                        ),
                    ]
                )


