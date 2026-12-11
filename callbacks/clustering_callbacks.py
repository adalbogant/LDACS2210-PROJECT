import base64
import numpy as np
from dash import html, Input, Output, State, callback
import plotly.graph_objects as go
from utils_class.general_utils import GeneralUtils
from clustering.clustering_evaluator import ClusteringEvaluator
from dimensionality_reduction.dr_evaluator import DREvaluator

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

    # ----- COMPUTE & STORE CLUSTER LABELS (Fixed without filters (to see populations "disappear")) -------
    def register_cluster_labels_callback(side):
        @callback(
            Output(f"cluster-labels-{side}", "data"),
            Input(f"pca-variance-{side}", "value"),
            Input(f"clustering-enabled-{side}", "value"),
            Input(f"clustering-method-{side}", "value"),
            Input(f"kmeans-n-clusters-{side}", "value"),
            Input(f"dbscan-epsilon-{side}", "value"),
            Input(f"dbscan-min-points-{side}", "value"),
            Input(f"dbscan-metric-{side}", "value"),
            Input(f"hierarchical-linkage-{side}", "value"),
            Input(f"hierarchical-cutoff-{side}", "value"),
            Input(f"hierarchical-metric-{side}", "value"),
        )
        def compute_cluster_labels(
            pca_variance, clustering_enabled, clustering_method,
            n_clusters, dbscan_epsilon, dbscan_min_points, dbscan_metric,
            hierarchical_linkage, hierarchical_cutoff, hierarchical_metric,
        ):
            enabled = "enabled" in (clustering_enabled or [])
            if not enabled:
                return None

            match clustering_method:
                case "kmeans":
                    params = {"n_clusters": n_clusters or 3}
                case "dbscan":
                    params = {
                        "radius_neighbour": dbscan_epsilon,
                        "size_neigh": dbscan_min_points or 5,
                        "metric": dbscan_metric,
                    }
                case "hierarchical":
                    params = {
                        "distance_threshold": hierarchical_cutoff or 5,
                        "linkage": hierarchical_linkage,
                        "metric": hierarchical_metric,
                    }
                case _:
                    params = {}

            return workflow.compute_cluster_store(pca_variance / 100, clustering_method, params)

    register_cluster_labels_callback("left")
    register_cluster_labels_callback("right")

    # ----- COLORING DROPDOWN : clusters are selectable in the "other" plot -------
    def register_coloring_dropdown_callback(side):
        other_side = "right" if side == "left" else "left"
        other_col = f"cluster_{other_side}"

        @callback(
            Output(f"coloring-label-{side}", "options"),
            Output(f"coloring-label-{side}", "value"),
            Input(f"cluster-labels-{other_side}", "data"),
            State(f"coloring-label-{side}", "value"),
        )
        def update_coloring_options(other_store, current_val):
            names = clustering_views.data.display_names
            cols = list(clustering_views.data.clinical_categorical_attr)
            if other_store and other_store.get("categories"):
                cols = [other_col] + cols  # Top of the dropdown to be obvious

            options = [{"label": names.get(c, c), "value": c} for c in cols]
            value = current_val if current_val in cols else cols[0]
            return options, value

    register_coloring_dropdown_callback("left")
    register_coloring_dropdown_callback("right")

    # ----- UPDATE FIGURES -------
    def register_figure_callback(side):
        other_side = "right" if side == "left" else "left"

        @callback(
            Output(f"scatterplot-clustering-{side}", "figure"),
            Output(f"scatterplot-title-{side}", "children"),
            Input("active-filters", "data"),
            Input(f"clustering-enabled-{side}", "value"),
            Input(f"coloring-label-{side}", "value"),
            Input(f"dr-algorithm-{side}", "value"),
            Input(f"tsne-perplexity-{side}", "value"),
            Input("cluster-labels-left", "data"),
            Input("cluster-labels-right", "data"),
            Input(f"scatterplot-clustering-{other_side}", "hoverData"),
            State(f"scatterplot-clustering-{other_side}", "figure"),
            State(f"pca-variance-{side}", "value"),
        )
        def update_clustering_zscores(
            filters, clustering_enabled, coloring,
            dr_algorithm, perplexity,
            labels_left, labels_right,
            hover_data, other_figure, pca_variance,
        ):
            df_filtered = filter_manager.apply_filters(
                filters, labels_left=labels_left, labels_right=labels_right
            )

            if df_filtered.empty:
                empty_fig = go.Figure()
                empty_fig.add_annotation(text="No patients match the active filters", showarrow=False)
                return empty_fig, "No matching patients"

            enabled = "enabled" in (clustering_enabled or [])
            coloring_label = f"cluster_{side}" if enabled else coloring

            # Foolproof : if it is a "mistake" (like the clustering is deselected just before updating)
            if coloring_label not in df_filtered.columns:
                coloring_label = clustering_views.data.clinical_categorical_attr[0]

            dr_params = {"perplexity": perplexity} if dr_algorithm == "tsne" else {}
            X_2d = workflow.compute_2D(df_filtered, dr_algorithm, dr_params)
            color_values = df_filtered[coloring_label].to_numpy()
            patients_ids = df_filtered["patient_id"].to_numpy()

            # Complete categories to fix the colors
            if coloring_label == "cluster_left":
                all_categories = (labels_left or {}).get("categories")
            elif coloring_label == "cluster_right":
                all_categories = (labels_right or {}).get("categories")
            else:
                all_categories = sorted(clustering_views.data.df[coloring_label].astype(str).unique())

            color_name = clustering_views.data.display_names.get(coloring_label, coloring_label).lower()
            title = (
                f"mRNA z-scores reduced to 2D via {general_utils.available_dr.get(dr_algorithm, dr_algorithm)} "
                f"colored by {color_name}"
            )
            if enabled:
                title += f", with a clustering applied on Principal Components explaining {pca_variance}% of the variance"

            figure = clustering_views.figure_maker.fig_scatter_2d(
                X_2d,
                color_values,
                coloring_label,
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
                    customdata = traces[curve_number].get("customdata")
                    if isinstance(customdata, dict) and "bdata" in customdata:
                        ids = np.frombuffer(
                            base64.b64decode(customdata["bdata"]),
                            dtype=np.dtype(customdata["dtype"]),
                        ).ravel()
                        if point_number < len(ids):
                            patient_id = ids[point_number]
                    elif customdata and point_number < len(customdata):
                        patient_id = customdata[point_number][0]

            figure = clustering_views.figure_maker.highlight_patient(figure, patient_id)
            return figure, title

    register_figure_callback("left")
    register_figure_callback("right")

    # ----- CLUSTERING QUALITY METRICS (Left, Right, + ARI) -------
    @callback(
        Output("clustering-metrics-left", "children"),
        Output("clustering-metrics-right", "children"),
        Output("clustering-ari-banner", "children"),
        Output("clustering-ari-banner", "style"),
        Input("cluster-labels-left", "data"),
        Input("cluster-labels-right", "data"),
        State("pca-variance-left", "value"),
        State("pca-variance-right", "value"),
        State("clustering-method-left", "value"),
        State("clustering-method-right", "value"),
        State("dbscan-metric-left", "value"),
        State("dbscan-metric-right", "value"),
        State("hierarchical-metric-left", "value"),
        State("hierarchical-metric-right", "value"),
    )
    def update_clustering_metrics(
        store_left, store_right,
        pca_var_left, pca_var_right,
        method_left, method_right,
        db_metric_left, db_metric_right,
        h_metric_left, h_metric_right,
    ):
        def build_card(store, pca_var, method, db_metric, h_metric):
            if not store or not store.get("labels"):
                return html.Span(
                    "Clustering disabled — enable clustering above to inspect metrics.",
                    className="empty-filters",
                )

            X_all, pids = workflow.get_clustering_input(pca_var / 100)
            labels_dict = store["labels"]
            labels = np.array([labels_dict[str(int(pid))] for pid in pids])

            metric = "euclidean"
            if method == "dbscan":
                metric = db_metric or "euclidean"
            elif method == "hierarchical":
                metric = h_metric or "euclidean"

            ev = ClusteringEvaluator(X_all, labels, metric=metric)

            metrics = {
                "Algorithm": general_utils.available_clusterings.get(method, method),
                "PCA input dim.": f"{X_all.shape[1]} PCs ({pca_var}% var.)",
                "# Clusters": ev.n_clusters,
                "Silhouette score [-1, 1] (↑ better)": (
                    f"{ev.silhouette_score:.3f}" if ev.silhouette_score is not None else "N/A (< 2 clusters)"
                ),
                "Davies-Bouldin Index (↓ better)": (
                    f"{ev.dbi:.3f}" if ev.dbi is not None else "N/A (< 2 clusters)"
                ),
            }
            if method == "dbscan":
                metrics["Noise points (label -1)"] = f"{ev.noise_ratio:.1%}"

            
            return clustering_views.layout_metrics_table(metrics)

        card_left = build_card(store_left, pca_var_left, method_left, db_metric_left, h_metric_left)
        card_right = build_card(store_right, pca_var_right, method_right, db_metric_right, h_metric_right)

        # When 2 active Clustering, comparing their clusters with ARI
        ari_banner = ""
        if store_left and store_right and store_left.get("labels") and store_right.get("labels"):
            pids = [str(int(pid)) for pid in clustering_views.data.df["patient_id"]]
            lbl_l = [store_left["labels"][p] for p in pids]
            lbl_r = [store_right["labels"][p] for p in pids]
            ari = ClusteringEvaluator.compare_partitions(lbl_l, lbl_r)
            ari_banner = f"Agreement between Left and Right clusterings — Adjusted Rand Index (ARI): {ari:.3f}"

        ari_style = {"display": "block"} if ari_banner else {"display": "none"}
        return card_left, card_right, ari_banner, ari_style

    # ----- DIMENSIONALITY REDUCTION QUALITY : R_NX(K) (Left vs Right) -------
    X_hd_full = clustering_views.data.df[list(clustering_views.data.df_zscores)].to_numpy(dtype=float)
    dr_evaluator = DREvaluator(X_hd_full)

    @callback(
        Output("dr-rnx-graph", "figure"),
        Input("dr-algorithm-left", "value"),
        Input("tsne-perplexity-left", "value"),
        Input("dr-algorithm-right", "value"),
        Input("tsne-perplexity-right", "value"),
    )
    def update_rnx_graph(dr_left, perp_left, dr_right, perp_right):
        def eval_side(dr_algo, perp):
            dr_params = {"perplexity": perp} if dr_algo == "tsne" else {}
            cache_key = (dr_algo, perp if dr_algo == "tsne" else None)

            # Si pas en cache, on récupère l'embedding 2D complet
            if cache_key not in dr_evaluator._cache:
                X_2d = workflow.compute_2D(clustering_views.data.df, dr_algo, dr_params)
                res = dr_evaluator.compute_rnx(X_2d, cache_key=cache_key)
            else:
                res = dr_evaluator._cache[cache_key]

            if dr_algo == "pca":
                var_2d = workflow.pca_utils.df_reduced_variance["cumulative_ratio"].iloc[1]     # Explained variance for 2D
                label = f"PCA ({var_2d:.1%} var.)"
            else:
                label = f"t-SNE (perp={perp})"
            return res, label

        rnx_left, label_left = eval_side(dr_left, perp_left)
        rnx_right, label_right = eval_side(dr_right, perp_right)
        return clustering_views.figure_maker.fig_rnx_comparison(
            rnx_left, label_left, rnx_right, label_right
        )    
