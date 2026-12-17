from dash import html, dcc
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import textwrap

from utils_class.data_utils import DataUtils
from utils_class.layout_utils import LayoutUtils
from utils_class.general_utils import GeneralUtils

class ClusteringFigures():
    def __init__(self, data_utils:DataUtils, general_utils:GeneralUtils=None):
        self.data = data_utils
        self.general = GeneralUtils() if general_utils is None else general_utils

    def fig_scatter_2d(self, X_2d, color_values, color_label, patient_ids, 
                       xaxis_title="x", yaxis_title="y", title=None, all_categories=None):
        is_discrete = (
            color_label in self.data.clinical_categorical_attr
            or (color_label in self.data.cluster_label_cols and all_categories is not None and len(set(color_values)) < 12)  # if more than 11 clusters, do not count them as discrete
        )
        if is_discrete:
            color_values = pd.Series(color_values).astype(str)
        # DataFrame necessary to have "custom_data" and be able to highlight a point based on another point patient id
        df_plot = pd.DataFrame({
                    "x": X_2d[:, 0],
                    "y": X_2d[:, 1],
                    "color": color_values,
                    "patient_id": patient_ids
                })
        
        # Wrap legend title
        label_legend = self.data.display_names.get(color_label, color_label)
        label_legend = "<br>".join(textwrap.wrap(label_legend, width=30))
        
        # Avoid moving colors when filtering (we fix the colors and the legend)
        color_map = None
        category_orders = None
        if is_discrete and all_categories:
            palette = self.general.categorical_palette
            color_map = {cat: palette[i % len(palette)] for i, cat in enumerate(all_categories)}
            category_orders = {"color": all_categories}

        figure = px.scatter(df_plot, x="x", y="y", color="color", custom_data=["patient_id"],
                            color_discrete_map=color_map,
                            category_orders=category_orders,
                            color_discrete_sequence=self.general.categorical_palette,
                            color_continuous_scale=self.general.sequential_palette)

        figure.update_traces(
            hovertemplate=(
                "x: %{x}<br>"
                "y: %{y}<br>"
                "Patient ID: %{customdata[0]}"
                "<extra></extra>"
            )
        )

        # Save raw category name in `meta` before wrapping `name` with <br>
        # Wrap legend labels (otherwise, the graph would be super squished)
        figure.for_each_trace(
            lambda trace: trace.update(
                meta=str(trace.name),
                name="<br>".join(textwrap.wrap(str(trace.name), width=20))
            )
        )

        figure.update_layout(
            xaxis_title=xaxis_title,
            yaxis_title=yaxis_title,
            title=title,
            legend_title_text=label_legend,
            coloraxis_colorbar_title_text = color_label,
            dragmode="lasso",
            legend=dict(itemdoubleclick=False)
        )

        return figure

    def highlight_patient(self, figure, patient_id):
        # Highlight a point based on its patient id
        for trace in figure.data:

            if patient_id is None:
                trace.selectedpoints = None
                continue

            # Indices of points in the trace corresponding to the patient id
            indices = [
                i for i, data in enumerate(trace.customdata)
                if data[0] == patient_id
            ]

            trace.selectedpoints = indices

        figure.update_traces(
            selected=dict(
                marker=dict(
                    opacity=1,
                    size=12,
                )
            ),
            unselected=dict(
                marker=dict(opacity=0.15)
            )
        )

        return figure

    def fig_rnx_comparison(self, rnx_left, label_left, rnx_right, label_right):
        figure = go.Figure()
        palette = self.general.categorical_palette

        figure.add_trace(go.Scatter(
            x=rnx_left["K"],
            y=rnx_left["r_nx"],
            mode="lines",
            name=f"Left — {label_left} (AUC = {rnx_left['auc']:.3f})",
            line=dict(color=palette[0], width=2.5),
            hovertemplate="K = %{x}<br>R_NX(K) = %{y:.3f}<extra>Left</extra>",
        ))

        figure.add_trace(go.Scatter(
            x=rnx_right["K"],
            y=rnx_right["r_nx"],
            mode="lines",
            name=f"Right — {label_right} (AUC = {rnx_right['auc']:.3f})",
            line=dict(color=palette[1], width=2.5, dash="dash"),
            hovertemplate="K = %{x}<br>R_NX(K) = %{y:.3f}<extra>Right</extra>",
        ))

        # Reference line : R_NX(K) = 0 (random projection)
        figure.add_hline(
            y=0, line_dash="dot", line_color="#888",
            annotation_text="Random baseline (0)",
            annotation_position="bottom right",
        )

        # Generate [1, 2, 5, 10, 20, 50, ...] up to max(K) for correct log axes labels
        max_k = int(max(rnx_left["K"][-1], rnx_right["K"][-1]))
        tickvals = []
        decade = 1
        while decade <= max_k:
            for mult in (1, 2, 5):
                val = mult * decade
                if val <= max_k:
                    tickvals.append(val)
            decade *= 10

        figure.update_layout(
            xaxis=dict(
                title="Neighborhood size K (log scale)",
                type="log",
                tickmode="array",
                tickvals=tickvals,
                ticktext=[str(v) for v in tickvals],
                ticks="outside",
                ticklen=8,
                # Display smaller ticks for intermediary values (3, 4, 6, 7, 8, 9, ...)
                minor=dict(
                    dtick="D1",
                    ticklen=4,
                    ticks="outside",
                    showgrid=True,
                ),
            ),
            yaxis=dict(
                title="R_NX(K)",
                range=[-0.05, 1.02],
            ),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
            margin=dict(l=50, r=20, t=40, b=45),
            height=320,
        )
        return figure

class ClusteringVisualisation():
    def __init__(self, data_utils:DataUtils, general_utils:GeneralUtils=None):
        self.general = GeneralUtils() if general_utils is None else general_utils
        self.data = data_utils
        self.layout = LayoutUtils(data_utils)
        self.figure_maker = ClusteringFigures(data_utils)

    def layout_controls_zscores(self, side="left", coloring_labels=None, display_names=None):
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
                    className="pre-clustering-pca-container",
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
                            figure={},
                            clear_on_unhover=True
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

    def layout_metrics_table(self, metrics_dict):
        return html.Table(
            html.Tbody([
                html.Tr([
                    html.Td(label, className="stats-label"),
                    html.Td(str(value), className="stats-value"),
                ])
                for label, value in metrics_dict.items()
            ]),
            className="stats-table",    # Once again, same behaviour
        )

    def layout_quality_section(self):
        return html.Div(
            className="wide-card",
            style={"display": "contents"},  # Children aligns in parent visualization grid
            children=[
                html.Div(
                    className="visualization-card",
                    children=[
                        html.H3("Clustering quality — Left"),
                        html.Div(id="clustering-metrics-left"),
                    ],
                ),
                html.Div(
                    className="visualization-card",
                    children=[
                        html.H3("Clustering quality — Right"),
                        html.Div(id="clustering-metrics-right"),
                    ],
                ),
                html.Div(id="clustering-ari-banner",
                         className="ari-banner",
                        style={"display": "none"}),
                html.Div(
                    className="visualization-card wide-card",
                    children=[
                        html.H3("Dimensionality reduction quality — R_NX(K) (Left vs Right)"),
                        dcc.Graph(id="dr-rnx-graph", figure={}),
                    ],
                ),
            ],
        )


