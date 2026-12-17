import base64
from copy import deepcopy
import numpy as np
from dash import html, Input, Output, State, ALL, ctx, callback, no_update

# ----------------------
# HELPERS
# ----------------------

def add_excluded_category(filters, column, value):
    value = str(value)
    # Remove the category from "included" in clinical
    if column in filters["clinical"] and value in filters["clinical"][column]:
        filters["clinical"][column].remove(value)
        if not filters["clinical"][column]:
            filters["clinical"].pop(column)
        return

    excluded = filters["clinical_exclude"].setdefault(column, [])
    if value not in excluded:
        excluded.append(value)

def extract_patient_ids_from_trace(trace):
    customdata = trace.get("customdata")
    if customdata is None:
        return []
    if isinstance(customdata, dict) and "bdata" in customdata:
        ids = np.frombuffer(
            base64.b64decode(customdata["bdata"]),
            dtype=np.dtype(customdata["dtype"])
        )
        return [int(x) for x in ids.ravel()]
    return [int(row[0]) for row in customdata]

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
    # Only one callback writing in the filter store, as Dash does not really allow (or yes but with many restrictions)
    # multiple callbacks writing in the same store
    @callback(
        Output("active-filters", "data"),
        Output("gene-checklist", "value"),
        Output("overview-graph", "clickData"),
        Output("stacked-normalised-bar-chart", "clickData"),
        Output("scatterplot-clustering-left", "selectedData"),
        Output("scatterplot-clustering-right", "selectedData"),
        Output("scatterplot-clustering-left", "restyleData"),
        Output("scatterplot-clustering-right", "restyleData"),
        Input("gene-checklist", "value"),
        Input("overview-graph", "clickData"),
        Input("overview-graph", "selectedData"),
        Input("stacked-normalised-bar-chart", "clickData"),
        Input("scatterplot-clustering-left", "selectedData"),
        Input("scatterplot-clustering-right", "selectedData"),
        Input("scatterplot-clustering-left", "restyleData"),
        Input("scatterplot-clustering-right", "restyleData"),
        Input({"type": "remove-filter", "section": ALL, "key": ALL}, "n_clicks"),       
                            # Correspond to the X button for filters' badges ; the ID is given by a dict to avoid dynamic issue (as button are created dynamically)
                            # section : clinical, clinical_ranges, mrna_ranges, genes
                            # key : cohort, name of a gene...
        Input("cluster-labels-left", "data"),
        Input("cluster-labels-right", "data"),
        State("active-filters", "data"),
        State("attribute-dropdown", "value"),
        State("variable-dropdown", "value"),
        State("barchart-xaxis-dropdown", "value"),
        State("clustering-enabled-left", "value"),
        State("clustering-enabled-right", "value"),
        State("coloring-label-left", "value"),
        State("coloring-label-right", "value"),
        State("scatterplot-clustering-left", "figure"),
        State("scatterplot-clustering-right", "figure"),
        prevent_initial_call=True,      # Dash normally runs all callbacks once when loading => here, it is useless
    )
    def update_filters(genes, ov_click, ov_select, bar_click,
        left_select, right_select, left_restyle, right_restyle,
        _n_clicks,
        cluster_labels_left, cluster_labels_right,
        current, attribute, variable, bar_x,
        clust_en_left, clust_en_right,
        color_left, color_right,
        fig_left, fig_right,
        ):
        NO_UPDATE_ALL = (no_update,) * 8
        RESET_EVENTS = (None, None, None, None, None, None)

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
                return NO_UPDATE_ALL
            section, key = ctx.triggered_id["section"], ctx.triggered_id["key"]
            if section == "genes":
                filters["genes"] = [g for g in filters["genes"] if g != key]
                checklist = filters["genes"]
            elif section in ("patients", "excluded_patients"):
                filters[section] = []
            else:
                filters[section].pop(key, None)

        elif prop == "gene-checklist.value":
            filters["genes"] = genes or []

        # 
        elif prop in ("cluster-labels-left.data", "cluster-labels-right.data"):
            col = "cluster_left" if prop.startswith("cluster-labels-left") else "cluster_right"
            filters["clinical"].pop(col, None)
            filters["clinical_exclude"].pop(col, None)

        # If the value is None, it is because we set clickData & co to None when returning (to make a distinction between two successive clicks on the same
        # element, as Dash only keeps the last click)
        elif value is None:
            return NO_UPDATE_ALL  # No update => we don't change the output(s)

        elif prop == "overview-graph.clickData":
            if data.get_variable_kind(attribute, variable) == "categorical":
                toggle_category(filters, variable, value["points"][0]["y"])   # bar horizontal -> y

        elif prop == "overview-graph.selectedData":
            if "range" in value and data.get_variable_kind(attribute, variable) == "numerical":
                section = "mrna_ranges" if attribute == "mRNA z-scores" else "clinical_ranges"
                set_range(filters, section, variable, value["range"]["x"])

        elif prop == "stacked-normalised-bar-chart.clickData":
            toggle_category(filters, bar_x, value["points"][0]["x"])


        # 2. Lasso / Box select on a scatter plot (clustering part)
        elif prop in (
            "scatterplot-clustering-left.selectedData",
            "scatterplot-clustering-right.selectedData",
        ):
            points = value.get("points", []) if isinstance(value, dict) else []
            is_left = prop.startswith("scatterplot-clustering-left")
            fig = fig_left if is_left else fig_right
            traces = (fig or {}).get("data", [])
            trace_ids = [extract_patient_ids_from_trace(t) for t in traces]

            selected_ids = []
            for p in points:
                if "customdata" in p and p["customdata"] is not None:
                    cd = p["customdata"]
                    selected_ids.append(int(cd[0] if isinstance(cd, (list, tuple)) else cd))
                else:
                    curve = p.get("curveNumber")
                    idx = p.get("pointNumber", p.get("pointIndex"))
                    if (
                        isinstance(curve, int)
                        and isinstance(idx, int)
                        and 0 <= curve < len(trace_ids)
                        and 0 <= idx < len(trace_ids[curve])
                    ):
                        selected_ids.append(trace_ids[curve][idx])

            # Empty selection ignored
            if selected_ids:
                filters["patients"] = sorted(set(selected_ids))

        # Click on the legend of a scatter plot
        elif prop in (
            "scatterplot-clustering-left.restyleData",
            "scatterplot-clustering-right.restyleData",
        ):
            edits, trace_indices = value
            if isinstance(edits, dict) and "visible" in edits:
                is_left = prop.startswith("scatterplot-clustering-left")
                fig = fig_left if is_left else fig_right
                clust_enabled = "enabled" in ((clust_en_left if is_left else clust_en_right) or [])
                color_col = ("cluster_left" if is_left else "cluster_right") if clust_enabled else (color_left if is_left else color_right)

                visibilities = edits["visible"]
                if not isinstance(visibilities, list):
                    visibilities = [visibilities] * len(trace_indices)

                traces = (fig or {}).get("data", [])
                for idx, vis in zip(trace_indices, visibilities):
                    if vis != "legendonly" or idx >= len(traces):
                        continue
                    raw_cat = traces[idx].get("meta") or traces[idx].get("legendgroup") or traces[idx].get("name", "")
                    add_excluded_category(filters, color_col, raw_cat)

        if filters == current:                  # If the filters didn't change -> do not call the other callbacks (figures, badges, checklist)
            return (no_update, no_update, *RESET_EVENTS)
        return (filters, checklist, *RESET_EVENTS)     # ClickData and SelectData are put to 0 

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
        for col, vals in filters.get("clinical_exclude", {}).items():
            badges.append(badge(f"{names.get(col, col)} ≠ {', '.join(vals)}", "clinical_exclude", col))
        for section in ("clinical_ranges", "mrna_ranges"):
            for col, b in filters[section].items():
                badges.append(badge(f"{names.get(col, col)} : {b['min']:.2f} – {b['max']:.2f}", section, col))
        for gene in filters["genes"]:
            badges.append(badge(f"Mutated {names.get(gene, gene)}", "genes", gene))
        if filters.get("patients"):
            badges.append(badge(f"Selected patients ({len(filters['patients'])})", "patients", "all"))

        return badges or html.Span("No active filters", className="empty-filters")