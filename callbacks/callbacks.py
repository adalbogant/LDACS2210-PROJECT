from dash import Input, Output, callback


def register_basic_graphs_callbacks(figure_maker, filter_manager):
    @callback(
        Output("stacked-normalised-bar-chart", "figure"),
        Input("barchart-xaxis-dropdown", "value"),
        Input("barchart-color-dropdown", "value"),
        Input("normalized-stacked-radio", "value"),
        Input("active-filters", "data"),
    )
    def update_bar(x, color, barnorm, filters):
        df = filter_manager.apply_filters(filters, exclude={x})     # x : variable whose graph is being displayed in the overview
        return figure_maker.fig_stacked_normalised_bar_chart(df, x, color, barnorm)

    @callback(
        Output("boxplot", "figure"),
        Input("boxplot-xaxis-dropdown", "value"),
        Input("boxplot-yaxis-dropdown", "value"),
        Input("boxplot-color-dropdown", "value"),
        Input("active-filters", "data"),
    )
    def update_box(x, y, color, filters):
        df = filter_manager.apply_filters(filters)
        return figure_maker.fig_boxplot_categorical(df, x, y, color)

    @callback(
        Output("kaplan-meier", "figure"),
        Input("kaplan-meier-group-dropdown", "value"),
        Input("active-filters", "data"),
    )
    def update_kaplan_meier(group, filters):
        updated_df = filter_manager.apply_filters(filters, df=figure_maker.data.df_extended_npi_groups)
        return figure_maker.fig_kaplan_meier(updated_df, group)



def register_overview_callbacks(overview, filter_manager):
    # LINK SECOND DROPDOWN (column name) TO THE FIRST (type of attribute)
    @callback(
        Output("variable-dropdown", "options"),
        Output("variable-dropdown", "value"),
        Input("attribute-dropdown", "value"),
    )
    def update_variable_dropdown(selected_attribute):
        variables = overview.data.df_type_data_dict[selected_attribute]
        options = [{"label": overview.data.display_names[v], "value": v} for v in variables]
        return options, variables[0]

    # LINK THE FIGURE & DISPLAYED STATS TO THE CHOSEN VARIABLE
    @callback(
        Output("overview-graph", "figure"),
        Output("overview-stats", "children"),
        Input("attribute-dropdown", "value"),
        Input("variable-dropdown", "value"),
        Input("active-filters", "data"),
    )
    def update_variable_overview(attribute, variable, filters):
        df = filter_manager.apply_filters(filters, exclude={variable})
        fig = overview.figure_maker.fig_distribution(df, attribute, variable)

        # Stats are filtered (>< figure)
        df_stats = filter_manager.apply_filters(filters)
        stats = overview.figure_maker.get_stats(df_stats, attribute, variable)
        return fig, overview.layout_stats_table(stats)
