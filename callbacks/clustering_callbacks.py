from dash import Input, Output, callback

def register_clustering_callbacks(
    workflow,
    clustering_views,
    filter_manager
):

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
            Input("underlaying-variance-dropdown", "value"),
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
            pca_variance,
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