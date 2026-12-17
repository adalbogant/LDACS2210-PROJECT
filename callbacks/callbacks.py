from dash import Input, Output, State, callback, no_update, ctx

MAX_CRAMER_VARS = 5     # For easy modification
MAX_NUM_CORR_VARS = 6

def available_cluster_cols(labels_left, labels_right):
    cols = []
    if labels_left and labels_left.get("categories"):
        cols.append("cluster_left")
    if labels_right and labels_right.get("categories"):
        cols.append("cluster_right")
    return cols


def register_basic_graphs_callbacks(figure_maker, filter_manager):
    # Update the dropdowns to include clusters if clustering is enabled
    @callback(
        Output("barchart-xaxis-dropdown", "options"),
        Output("barchart-xaxis-dropdown", "value"),
        Output("barchart-color-dropdown", "options"),
        Output("barchart-color-dropdown", "value"),
        Output("boxplot-xaxis-dropdown", "options"),
        Output("boxplot-xaxis-dropdown", "value"),
        Output("boxplot-color-dropdown", "options"),
        Output("boxplot-color-dropdown", "value"),
        Output("kaplan-meier-group-dropdown", "options"),
        Output("kaplan-meier-group-dropdown", "value"),
        Input("cluster-labels-left", "data"),
        Input("cluster-labels-right", "data"),
        State("barchart-xaxis-dropdown", "value"),
        State("barchart-color-dropdown", "value"),
        State("boxplot-xaxis-dropdown", "value"),
        State("boxplot-color-dropdown", "value"),
        State("kaplan-meier-group-dropdown", "value"),
    )
    def update_clinical_dropdowns(
        labels_left, labels_right,
        bar_x, bar_c, box_x, box_c, km_g
    ):
        data = figure_maker.data
        names = data.display_names
        clust_cols = available_cluster_cols(labels_left, labels_right)

        base_cols = clust_cols + list(data.clinical_categorical_attr)
        base_opts = [{"label": names.get(c, c), "value": c} for c in base_cols]

        km_excluded = {"death_from_cancer", "overall_survival_months", "overall_survival"}
        km_cols = clust_cols + [c for c in data.df_extended_clinical_categorical_attr if c not in km_excluded]
        km_opts = [{"label": names.get(c, c), "value": c} for c in km_cols]

        return (
            base_opts, bar_x if bar_x in base_cols else "cohort",
            base_opts, bar_c if bar_c in base_cols else "pam50_+_claudin-low_subtype",
            base_opts, box_x if box_x in base_cols else base_cols[0],
            base_opts, box_c if box_c in base_cols else base_cols[0],
            km_opts, km_g if km_g in km_cols else "npi_group",
        )

    @callback(
        Output("stacked-normalised-bar-chart", "figure"),
        Output("stacked-normalised-bar-chart-title", "children"),
        Input("barchart-xaxis-dropdown", "value"),
        Input("barchart-color-dropdown", "value"),
        Input("normalized-stacked-radio", "value"),
        Input("active-filters", "data"),
        Input("cluster-labels-left", "data"),
        Input("cluster-labels-right", "data"),
    )
    def update_bar(x, color, barnorm, filters, labels_left, labels_right):
        df = filter_manager.apply_filters(
            filters, exclude={x}, labels_left=labels_left, labels_right=labels_right
        )
        title = f"{"Normalised percentage" if barnorm == "percent" else "Number"} of patients by {figure_maker.data.display_names.get(x, x)},\
                     stacked by {figure_maker.data.display_names.get(color, color)}"
        if x not in df.columns or color not in df.columns:
            return no_update, title
        return figure_maker.fig_stacked_normalised_bar_chart(df, x, color, barnorm), title

    @callback(
        Output("boxplot", "figure"),
        Output("boxplot-title", "children"),
        Input("boxplot-xaxis-dropdown", "value"),
        Input("boxplot-yaxis-dropdown", "value"),
        Input("boxplot-color-dropdown", "value"),
        Input("active-filters", "data"),
        Input("cluster-labels-left", "data"),
        Input("cluster-labels-right", "data"),
    )
    def update_box(x, y, color, filters, labels_left, labels_right):
        df = filter_manager.apply_filters(
            filters, labels_left=labels_left, labels_right=labels_right
        )
        title = f"Boxplot of {figure_maker.data.display_names.get(y, y)}\
                             according to {figure_maker.data.display_names.get(x, x)},\
                                  grouped by {figure_maker.data.display_names.get(color, color)}"
        if x not in df.columns or color not in df.columns:
            return no_update, title
        return figure_maker.fig_boxplot_categorical(df, x, y, color), title

    @callback(
        Output("kaplan-meier", "figure"),
        Output("kaplan-meier-title", "children"),
        Input("kaplan-meier-group-dropdown", "value"),
        Input("active-filters", "data"),
        Input("cluster-labels-left", "data"),
        Input("cluster-labels-right", "data"),
    )
    def update_kaplan_meier(group, filters, labels_left, labels_right):
        # Fixed colors !
        full_df = filter_manager.attach_cluster_labels(
            figure_maker.data.df_extended_npi_groups, labels_left, labels_right
        )
        title = f"Kaplan-Meier curves for survival per {group}"
        if group not in full_df.columns:
            return no_update, title
        color_dict = figure_maker.data.group_colors(group, df=full_df)
        updated_df = filter_manager.apply_filters(
            filters, df=figure_maker.data.df_extended_npi_groups,
            labels_left=labels_left, labels_right=labels_right,
        )
        return figure_maker.fig_kaplan_meier(updated_df, group, group_color_dict=color_dict), title

    # Dropdown options for Cramer's V : include the clusters if any and block the view for more than MAX_CRAMER_VARS
    @callback(
        Output("cramers-heatmap-dropdown", "options"),
        Output("cramers-heatmap-dropdown", "value"),
        Input("cluster-labels-left", "data"),
        Input("cluster-labels-right", "data"),
        Input("cramers-heatmap-dropdown", "value"),
    )
    def update_cramers_dropdown(labels_left, labels_right, selected):
        data = figure_maker.data
        names = data.display_names
        clust_cols = available_cluster_cols(labels_left, labels_right)
        gene_cols = list(data.df_genes)
        gene_set = set(gene_cols)
        all_cols = clust_cols + list(data.clinical_categorical_attr) + gene_cols
        selected = selected or []
        # Troncated the list of selected columns + verify if cluster ok (with all_cols)
        cleaned = [c for c in selected if c in all_cols][:MAX_CRAMER_VARS]
        limit_reached = len(cleaned) >= MAX_CRAMER_VARS

        options = [
            {
                "label": (
                    f"Mutated {names.get(c, c).upper()}"
                    if c in gene_set
                    else names.get(c, c)
                ),
                "value": c,
                "disabled": limit_reached and (c not in cleaned),
            }
            for c in all_cols
        ]

        new_value = cleaned if cleaned != selected else no_update       # If nothing changed -> no update
        return options, new_value

    # Apply filters + reaction to clusters + reaction to dropdown to update the figure
    @callback(
        Output("cramers-v-heatmap", "figure"),
        Input("cramers-heatmap-dropdown", "value"),
        Input("active-filters", "data"),
        Input("cluster-labels-left", "data"),
        Input("cluster-labels-right", "data"),
    )
    def update_cramers_heatmap(columns, filters, labels_left, labels_right):
        df = filter_manager.apply_filters(
            filters, labels_left=labels_left, labels_right=labels_right
        )
        valid_cols = [c for c in (columns or []) if c in df.columns]
        return figure_maker.fig_cramers_v_heatmap(df, valid_cols)

    @callback(
        Output("num-corr-dropdown", "options"),
        Output("num-corr-dropdown", "value"),
        Input("num-corr-dropdown", "value"),
    )
    def update_num_corr_dropdown(selected):
        data = figure_maker.data
        names = data.display_names
        num_cols = [c for c in data.clinical_numerical_attr if c != "patient_id"]
        gene_cols = list(data.df_genes)
        gene_set = set(gene_cols)
        all_cols = num_cols + gene_cols

        selected = selected or []
        cleaned = [c for c in selected if c in all_cols][:MAX_NUM_CORR_VARS]
        limit_reached = len(cleaned) >= MAX_NUM_CORR_VARS

        options = [
            {
                "label": (f"Mutated {names.get(c, c).upper()} (0/1)" if c in gene_set else names.get(c, c)),
                "value": c,
                "disabled": limit_reached and (c not in cleaned),
            }
            for c in all_cols
        ]
        return options, (cleaned if cleaned != selected else no_update)

    @callback(
        Output("numerical-corr-heatmap", "figure"),
        Input("num-corr-dropdown", "value"),
        Input("num-corr-method-radio", "value"),
        Input("active-filters", "data"),
        Input("cluster-labels-left", "data"),
        Input("cluster-labels-right", "data"),
    )
    def update_num_corr_heatmap(columns, method, filters, labels_left, labels_right):
        df = filter_manager.apply_filters(
            filters, labels_left=labels_left, labels_right=labels_right
        )
        valid_cols = [c for c in (columns or []) if c in df.columns]
        return figure_maker.fig_numerical_corr_heatmap(df, valid_cols, method=method)


def register_overview_callbacks(overview, filter_manager):
    # LINK SECOND DROPDOWN (column name) TO THE FIRST (type of attribute) + CLUSTERS
    @callback(
        Output("variable-dropdown", "options"),
        Output("variable-dropdown", "value"),
        Input("attribute-dropdown", "value"),
        Input("cluster-labels-left", "data"),
        Input("cluster-labels-right", "data"),
        State("variable-dropdown", "value"),
    )
    def update_variable_dropdown(selected_attribute, labels_left, labels_right, current_var):
        variables = list(overview.data.df_type_data_dict[selected_attribute])
        if selected_attribute == "Clinical attributes":
            variables = available_cluster_cols(labels_left, labels_right) + variables
        options = [{"label": overview.data.display_names[v], "value": v} for v in variables]
        value = current_var if current_var in variables else variables[0]
        return options, value

    # LINK THE FIGURE & DISPLAYED STATS TO THE CHOSEN VARIABLE
    @callback(
        Output("overview-graph", "figure"),
        Output("overview-stats", "children"),
        Input("attribute-dropdown", "value"),
        Input("variable-dropdown", "value"),
        Input("active-filters", "data"),
        Input("cluster-labels-left", "data"),
        Input("cluster-labels-right", "data"),
    )
    def update_variable_overview(attribute, variable, filters, labels_left, labels_right):
        df = filter_manager.apply_filters(
            filters, exclude={variable}, labels_left=labels_left, labels_right=labels_right
        )
        if variable not in df.columns:
            return no_update, no_update
        fig = overview.figure_maker.fig_distribution(df, attribute, variable)

        df_stats = filter_manager.apply_filters(
            filters, labels_left=labels_left, labels_right=labels_right
        )
        stats = overview.figure_maker.get_stats(df_stats, attribute, variable)
        return fig, overview.layout_stats_table(stats)
    
def register_info_modal_callbacks():
    @callback(
        Output("info-modal", "style"),
        Input("info-button", "n_clicks"),
        Input("info-modal-close", "n_clicks"),
        Input("info-modal-backdrop", "n_clicks"),
        prevent_initial_call=True,
    )
    def toggle_info_modal(open_clicks, close_clicks, backdrop_clicks):
        if ctx.triggered_id == "info-button":
            return {"display": "flex"}
        return {"display": "none"}