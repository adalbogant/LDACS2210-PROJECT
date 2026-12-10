from copy import deepcopy
from dash import html, Input, Output, State, ALL, ctx, callback, no_update

# ----------------------
# HELPERS
# ----------------------

def toggle_category(filters, column, value):
    values = filters["clinical"].setdefault(column, [])
    value = str(value)  # ClickData -> return str => keep the same format
    if value in values:
        values.remove(value)    # Re-click = deselecting the filter
    else:
        values.append(value)
    if not values:
        filters["clinical"].pop(column) # If no more filter for this attribute -> pop it 


def set_range(filters, section, column, x_range):
    lo, hi = sorted(x_range)
    filters[section][column] = {"min": lo, "max": hi}

# -------------------
# CALLBACKS
# -------------------
def register_filter_callbacks(data):
    # TODO : translate comments

    # Only one callback writing in the filter store, as Dash does not really allow (or yes but with many restrictions)
    # multiple callbacks writing in the same store
    @callback(
        Output("active-filters", "data"),
        Output("gene-checklist", "value"),
        Output("overview-graph", "clickData"),
        Output("stacked-normalised-bar-chart", "clickData"),
        Input("gene-checklist", "value"),
        Input("overview-graph", "clickData"),
        Input("overview-graph", "selectedData"),
        Input("stacked-normalised-bar-chart", "clickData"),
        Input({"type": "remove-filter", "section": ALL, "key": ALL}, "n_clicks"),       
                            # Correspond to the X button for filters' badges ; the ID is given by a dict to avoid dynamic issue (as button are created dynamically)
                            # section : clinical, clinical_ranges, mrna_ranges, genes
                            # key : cohort, name of a gene...
        State("active-filters", "data"),
        State("attribute-dropdown", "value"),
        State("variable-dropdown", "value"),
        State("barchart-xaxis-dropdown", "value"),
        prevent_initial_call=True,      # Dash normally runs all callbacks once when loading => here, it is useless
    )
    def update_filters(genes, ov_click, ov_select, bar_click, _n_clicks,
                       current, attribute, variable, bar_x):
        # Some inputs are not used, because what is interesting is triggering the callback (via Input), but the property and value is given below
        prop = ctx.triggered[0]["prop_id"]      # What input has changed (e.g. is it the overview-graph.clickData?)
        value = ctx.triggered[0]["value"]       # What is the new value
        filters = deepcopy(current)
        checklist = no_update

        # ctx.triggered_id -> ID of the triggered component (like overview-graph)
        # For badges' x button, as it is created dynamically, it has a dict for ID 
        # This condition is True if a badge has been deleted
        if isinstance(ctx.triggered_id, dict):
            if not value:       # The "click" on the badge comes from its creation
                return no_update, no_update, no_update, no_update
            section, key = ctx.triggered_id["section"], ctx.triggered_id["key"]
            if section == "genes":
                filters["genes"] = [g for g in filters["genes"] if g != key]
                checklist = filters["genes"]
            else:
                filters[section].pop(key, None)

        elif prop == "gene-checklist.value":
            filters["genes"] = genes or []

        # If the value is None, it is because we set clickData & co to None when returning (to make a distinction between two successive clicks on the same
        # element, as Dash only keeps the last click)
        elif value is None:
            return no_update, no_update, no_update, no_update  # No update => we don't change the output(s)

        elif prop == "overview-graph.clickData":
            if data.get_variable_kind(attribute, variable) == "categorical":
                toggle_category(filters, variable, value["points"][0]["y"])   # bar horizontal -> y

        elif prop == "overview-graph.selectedData":
            if "range" in value and data.get_variable_kind(attribute, variable) == "numerical":
                section = "mrna_ranges" if attribute == "mRNA z-scores" else "clinical_ranges"
                set_range(filters, section, variable, value["range"]["x"])

        elif prop == "stacked-normalised-bar-chart.clickData":
            toggle_category(filters, bar_x, value["points"][0]["x"])

        if filters == current:                  # If the filters didn't change -> do not call the other callbacks (figures, badges, checklist)
            return no_update, no_update, None, None
        return filters, checklist, None, None      # ClickData and SelectData are put to 0 

    # Build badges
    @callback(
        Output("active-filters-badges", "children"),
        Input("active-filters", "data"),
    )
    def render_badges(filters):
        names = data.display_names

        def badge(label, section, key):
            return html.Span(className="filter-badge", children=[
                label,
                html.Button("×", n_clicks=0, className="filter-badge-close",
                            id={"type": "remove-filter", "section": section, "key": key}),
            ])

        badges = []
        for col, vals in filters["clinical"].items():
            badges.append(badge(f"{names.get(col, col)} : {', '.join(vals)}", "clinical", col))
        for section in ("clinical_ranges", "mrna_ranges"):
            for col, b in filters[section].items():
                badges.append(badge(f"{names.get(col, col)} : {b['min']:.2f} – {b['max']:.2f}", section, col))
        for gene in filters["genes"]:
            badges.append(badge(f"Mutated {names.get(gene, gene)}", "genes", gene))

        return badges or html.Span("No active filters", className="empty-filters")