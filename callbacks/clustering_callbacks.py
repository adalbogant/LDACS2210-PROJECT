from dash import Input, Output, callback
from utils_class.general_utils import GeneralUtils

def register_clustering_callbacks(
    workflow,
    clustering_views,
    filter_manager,
    general_utils:GeneralUtils=None
): 
    general_utils = GeneralUtils() if general_utils is None else general_utils 

    # --------- LEFT FIGURE ----------
    @callback(
            Output("clustering-method-container-left", "style"),
            Output("coloring-label-container-left", "style"),

            Input("clustering-enabled-left", "value")
    )
    def update_clustering_controls_left(clustering_enabled):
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
            Output("kmeans-parameters-left", "style"),
            Output("dbscan-parameters-left", "style"),
            Output("hierarchical-parameters-left", "style"),

            Input("clustering-enabled-left", "value"),
            Input("clustering-method-left", "value")
    )
    def update_clustering_parameters_left(clustering_enabled, method):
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
        Output("hierarchical-metric-left", "options"),
        Output("hierarchical-metric-left", "value"),
        Input("hierarchical-linkage-left", "value"),
        Input("hierarchical-metric-left", "value"),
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
            Output("scatterplot-clustering-left", "figure"),
    
            Input("active-filters", "data"),
            Input("pca-variance-left", "value"),
            
        )
    def update_clustering_zscores_left(filters, pca_variance):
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

 # --------- RIGHT FIGURE ----------
    @callback(
            Output("clustering-method-container-right", "style"),
            Output("coloring-label-container-right", "style"),

            Input("clustering-enabled-right", "value")
    )
    def update_clustering_controls_right(clustering_enabled):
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
            Output("kmeans-parameters-right", "style"),
            Output("dbscan-parameters-right", "style"),
            Output("hierarchical-parameters-right", "style"),

            Input("clustering-enabled-right", "value"),
            Input("clustering-method-right", "value")
    )
    def update_clustering_parameters_right(clustering_enabled, method):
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
        Output("hierarchical-metric-right", "options"),
        Output("hierarchical-metric-right", "value"),
        Input("hierarchical-linkage-right", "value"),
        Input("hierarchical-metric-right", "value"),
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
            Output("scatterplot-clustering-right", "figure"),
    
            Input("active-filters", "data"),
            Input("pca-variance-right", "value"),
            
        )
    def update_clustering_zscores_right(filters, pca_variance):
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