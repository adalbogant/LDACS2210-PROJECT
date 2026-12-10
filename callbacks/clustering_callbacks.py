from dash import Input, Output, callback
from utils_class.general_utils import GeneralUtils

def register_clustering_callbacks(
    workflow,
    clustering_views,
    filter_manager,
    general_utils:GeneralUtils=None
): 
    general_utils = GeneralUtils() if general_utils is None else general_utils 

    @callback(
            Output("clustering-method-container", "style"),
            Output("coloring-label-container", "style"),

            Input("clustering-enabled", "value")
    )
    def update_clustering_controls(clustering_enabled):
        """Based on clustering enabled or not -> display the available methods"""
        enabled = "enabled" in clustering_enabled
        if enabled:
            return (
                {"display": "flex"},
                {"display": "none"}
            )
        else:
            return (
                {"display": "none"},
                {"display": "block"}
            )

    @callback(
            Output("kmeans-parameters", "style"),
            Output("dbscan-parameters", "style"),
            Output("hierarchical-parameters", "style"),

            Input("clustering-enabled", "value"),
            Input("clustering-method", "value")
    )
    def update_clustering_parameters(clustering_enabled, method):
        enabled = "enabled" in clustering_enabled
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

    @callback(
        Output("hierarchical-metric", "options"),
        Output("hierarchical-metric", "value"),
        Input("hierarchical-linkage", "value"),
        Input("hierarchical-metric", "value"),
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

    # TODO Faire le vrai callback
    # @callback(
    #     Output("scatterplot-clustering", "figure"),

    #     Input("active-filters", "data"),
    #     Input("underlaying-variance-dropdown", "value"),
    #     Input("clustering-algorithm-dropdown", "value"),
    #     Input("kmeans-n-clusters-dropdown", "value"),
    #     Input("dr-algorithm-dropdown", "value"),
    #     Input("coloring-dropdown", "value")
    # )
    # def update_clustering(
    #     filters,
    #     pca_variance,
    #     clustering_algo,
    #     n_clusters,
    #     dr_algo,
    #     coloring
    # ):

    #     # 1. Apply filters
    #     df_filtered = filter_manager.apply_filters(filters)

    #     # 2. Prepare clustering parameters
    #     clustering_params = {}

    #     if clustering_algo == "kmeans":
    #         clustering_params = {
    #             "n_clusters": n_clusters
    #         }

    #     # 3. Prepare dimensionality reduction parameters
    #     dr_params = {}

    #     # 4. Run workflow
    #     X_2d, color_values, color_label = workflow.run_workflow(
    #         df_filtered,
    #         pca_variance,
    #         clustering_algo,
    #         clustering_params,
    #         dr_algo,
    #         dr_params,
    #         coloring
    #     )

    #     # 5. Build Plotly figure
    #     return clustering_views.figure_maker.fig_scatter_2d(
    #         X_2d,
    #         color_values,
    #         color_label
    #     )

    @callback(
            Output("scatterplot-clustering", "figure"),
    
            Input("active-filters", "data"),
            Input("pca-variance", "value"),
            
        )
    def update_clustering_minimal(filters, pca_variance):
        # 1. Apply filters
        df_filtered = filter_manager.apply_filters(filters)

        # 2. Prepare clustering parameters
        clustering_params = {}

        clustering_algo = "kmeans"
        clustering_params = {
            "n_clusters": 5
        }

        # 3. Prepare dimensionality reduction parameters
        dr_params = {}

        # 4. Run workflow
        X_2d, color_values, color_label = workflow.run_workflow(
            df_filtered,
            pca_variance/100,
            clustering_algo,
            clustering_params,
            "pca",
            dr_params,
            "cluster"
        )

        # 5. Build Plotly figure
        return clustering_views.figure_maker.fig_scatter_2d(
            X_2d,
            color_values,
            color_label
        )