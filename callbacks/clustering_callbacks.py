import base64
import numpy as np
from dash import Input, Output, State, callback
import plotly.graph_objects as go
from utils_class.general_utils import GeneralUtils

def register_clustering_callbacks(workflow, clustering_views, filter_manager, general_utils:GeneralUtils=None): 
    general_utils = GeneralUtils() if general_utils is None else general_utils 

    # ------ CLUSTERING CONTROL CALLBACK : enabled? ------
    def register_clustering_control_callback(side):
        @callback(
                Output(f"clustering-method-container-{side}", "style"),
                Output(f"coloring-label-container-{side}", "style"),
                Output(f"pre-clustering-pca-container-{side}", "style"),

                Input(f"clustering-enabled-{side}", "value")
        )
        def update_clustering_controls(clustering_enabled):
            """Based on clustering enabled or not -> display the available methods"""
            enabled = "enabled" in (clustering_enabled or [])
            if enabled:
                return (
                    {"display": "flex"},
                    {"display": "none"},
                    {"display": "block"}
                )
            else:
                return (
                    {"display": "none"},
                    {"display": "block"},
                    {"display": "none"}
                )

    register_clustering_control_callback("left")
    register_clustering_control_callback("right")

    # ------- CLUSTERING PARAMETERS : which parameters to show based on the selected methods --------
    def register_clustering_parameters_callback(side):
        @callback(
                Output(f"kmeans-parameters-{side}", "style"),
                Output(f"dbscan-parameters-{side}", "style"),
                Output(f"hierarchical-parameters-{side}", "style"),

                Input(f"clustering-enabled-{side}", "value"),
                Input(f"clustering-method-{side}", "value")
        )
        def update_clustering_parameters(clustering_enabled, method):
            enabled = "enabled" in (clustering_enabled or [])
            if not enabled:
                return (
                    {"display": "none"},
                    {"display": "none"},
                    {"display": "none"},
                )

            return (
                {"display": "flex"} if method == "kmeans" else {"display": "none"},
                {"display": "flex"} if method == "dbscan" else {"display": "none"},
                {"display": "flex"} if method == "hierarchical" else {"display": "none"},
            )   

    register_clustering_parameters_callback("left")
    register_clustering_parameters_callback("right")

    # -------- HIERARCHICAL METRIC : mask other metrics than "euclidean" with ward linkage
    def register_hierarchical_metric_callback(side):
        @callback(
            Output(f"hierarchical-metric-{side}", "options"),
            Output(f"hierarchical-metric-{side}", "value"),
            Input(f"hierarchical-linkage-{side}", "value"),
            Input(f"hierarchical-metric-{side}", "value"),
        )
        # Force the metric to be euclidean with Ward linkage
        def update_hierarchical_metrics(linkage, current_metric):

            if linkage == "ward":
                options = [
                    {"label": "Euclidean", "value": "euclidean"}
                ]
                return options, "euclidean"

            options = [
                {"label": label, "value": value}
                for value, label in general_utils.hierarchical_metrics.items()
            ]

            valid_metrics = list(general_utils.hierarchical_metrics)

            value = (
                current_metric
                if current_metric in valid_metrics
                else valid_metrics[0]
            )

            return options, value 
    register_hierarchical_metric_callback("left")
    register_hierarchical_metric_callback("right")

    # -------- DR : PERPLEXITY FOR t-SNE -------
    def register_tsne_perplexity_callback(side):
        @callback(
            Output(f"tsne-perplexity-container-{side}", "style"),
            Input(f"dr-algorithm-{side}", "value")
        )
        def update_dr_param(selected_dr):
            match selected_dr:
                case "pca":
                    return {"display" : "none"}
                case "tsne":
                    return {"display" : "block"}
                case _:
                    raise ValueError("Unimplemented dimensionality reduction algorithm")
    register_tsne_perplexity_callback("left")
    register_tsne_perplexity_callback("right")

    # ----- UPDATE FIGURES -------
    def register_figure_callback(side):
        other_side = "right" if side == "left" else "left"

        @callback(
            Output(f"scatterplot-clustering-{side}", "figure"),
            Output(f"scatterplot-title-{side}", "children"),

            # Global filters
            Input("active-filters", "data"),

            # Underlaying PCA (before clustering)
            Input(f"pca-variance-{side}", "value"),

            # Clustering : enabled? Which method?
            Input(f"clustering-enabled-{side}", "value"),
            Input(f"clustering-method-{side}", "value"),
            Input(f"coloring-label-{side}", "value"),

            # KMeans
            Input(f"kmeans-n-clusters-{side}", "value"),

            # DBSCAN
            Input(f"dbscan-epsilon-{side}", "value"),
            Input(f"dbscan-min-points-{side}", "value"),
            Input(f"dbscan-metric-{side}", "value"),

            # Hierarchical
            Input(f"hierarchical-linkage-{side}", "value"),
            Input(f"hierarchical-cutoff-{side}", "value"),
            Input(f"hierarchical-metric-{side}", "value"),

            # Dimensionality reduction
            Input(f"dr-algorithm-{side}", "value"),
            Input(f"tsne-perplexity-{side}", "value"),

            # Highlight selected points
            Input(f"scatterplot-clustering-{other_side}", "hoverData"),
            State(f"scatterplot-clustering-{other_side}", "figure"),
        )
        def update_clustering_zscores(
            filters,
            pca_variance,
            clustering_enabled, clustering_method, coloring,
            n_clusters,
            dbscan_epsilon, dbscan_min_points, dbscan_metric,
            hierarchical_linkage, hierarchical_cutoff, hierarchical_metric,
            dr_algorithm, perplexity,
            hover_data, other_figure
        ):

            # 1. Apply global filters
            df_filtered = filter_manager.apply_filters(filters)
            if df_filtered.empty:
                empty_fig = go.Figure()
                empty_fig.add_annotation(
                    text="No patients match the active filters",
                    showarrow=False, font=dict(size=14)
                )
                return empty_fig, "No matching patients"
            # 2. Prepare clustering parameters
            enabled = "enabled" in (clustering_enabled or [])

            if enabled:
                clustering_algo = clustering_method

                match clustering_method:

                    case "kmeans":
                        clustering_params = {
                            "n_clusters": n_clusters or 3
                        }

                    case "dbscan":
                        clustering_params = {
                            "radius_neighbour": dbscan_epsilon,
                            "size_neigh": dbscan_min_points or 5,
                            "metric": dbscan_metric
                        }

                    case "hierarchical":
                        clustering_params = {
                            "distance_threshold": hierarchical_cutoff or 5,
                            "linkage": hierarchical_linkage,
                            "metric": hierarchical_metric
                        }

                    case _:
                        clustering_params = {}

            else:
                clustering_algo = None
                clustering_params = {}

            # 3. Prepare dimensionality reduction parameters
            match dr_algorithm:
                case "pca":
                    dr_params = {}
                case "tsne":
                    dr_params = {"perplexity" : perplexity}
                case _:
                    raise ValueError("Unimplemented dimensionality reduction algorithm")

            # 4. Determine coloring
            coloring_label = "cluster" if enabled else coloring

            # 5. Run workflow
            # If too little points for kmeans (compared to the number of clusters) -> go to clinical attributes
            if enabled and (
                (clustering_algo == "kmeans" and len(df_filtered) < clustering_params["n_clusters"])
                or (clustering_algo == "hierarchical" and len(df_filtered) < 2)
            ):
                clustering_algo = None
                clustering_params = {}
                coloring_label = coloring
                enabled = False
            X_2d, color_values, color_label, patients_ids, all_categories = workflow.run_workflow(
                df_filtered=df_filtered,
                pca_explained_var=pca_variance / 100,
                clustering_algo=clustering_algo,
                clustering_params=clustering_params,
                dr_algo=dr_algorithm,
                dr_params=dr_params,
                coloring=coloring_label
            )

            # 6. Build figure
            color_name = clustering_views.data.display_names.get(coloring_label, coloring_label).lower()
            title = f"mRNA z-scores reduced to 2D via {general_utils.available_dr.get(dr_algorithm, dr_algorithm)}\
                    colored by {color_name}"
            if enabled:
                title += f", with a clustering applied on Principal Components of mRNA z-scores explaining {pca_variance}% of the variance"

            figure = clustering_views.figure_maker.fig_scatter_2d(
                        X_2d,
                        color_values,
                        color_label,
                        patients_ids,
                        xaxis_title="First component",
                        yaxis_title="Second component",
                        all_categories=all_categories,
                    )

            # Highlight corresponding patient from the other graph
            patient_id = None
            if hover_data and hover_data.get("points") and other_figure:
                point = hover_data["points"][0]
                curve_number = point["curveNumber"]
                point_number = point["pointNumber"]
                traces = other_figure.get("data", [])

                if curve_number < len(traces):
                    trace = traces[curve_number]
                    customdata = trace.get("customdata")

                    if isinstance(customdata, dict) and "bdata" in customdata:
                        ids = np.frombuffer(
                            base64.b64decode(customdata["bdata"]),
                            dtype=np.dtype(customdata["dtype"])
                        ).ravel()
                        if point_number < len(ids):
                            patient_id = ids[point_number]
                    elif customdata and point_number < len(customdata):
                        patient_id = customdata[point_number][0]

            figure = clustering_views.figure_maker.highlight_patient(
                figure, patient_id
            )

            return figure, title

    # Register one callback for each figure
    register_figure_callback("left")
    register_figure_callback("right")