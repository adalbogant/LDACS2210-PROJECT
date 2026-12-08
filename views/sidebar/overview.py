from dash import Dash, html, dcc, Input, Output, callback
import plotly.express as px
import pandas as pd
from utils import get_variable_kind, column_name_display_name
from preprocessing.impute_missing_data import write_imputed_data

# TODO : Load the data only once in "app.py" if possible ; define here functions
FILEPATH = "data/METABRIC.csv"
FILEPATH_IMPUTED = "data/METABRIC_imputed.csv"

#### IMPORT DATASET WITH IMPUTED VALUES ####
try:
    df = pd.read_csv(FILEPATH_IMPUTED, low_memory=False)
except FileNotFoundError:
    write_imputed_data(FILEPATH, FILEPATH_IMPUTED)
    df = pd.read_csv(FILEPATH_IMPUTED)
df = df.copy() # To avoid warnings about fragmentation

# --------------------------------------------------
# SIDEBAR : VARIABLE OVERVIEW
# --------------------------------------------------

type_data_names = ["Clinical attributes", "mRNA Z-scores"]
type_data = {"Clinical attributes": df.columns[:31].tolist(), 
                "mRNA Z-scores": sorted(df.columns[31:520].tolist()), 
                # "Gene Mutations": sorted(df.columns[520:].tolist()) TODO : maybe decomment? (then add in type_data_names Gene mutations)
                }
    # The last two are sorted by alphabetical order for convenience, as there are many of them
    # The first one is not, as they already seem sorted by "precision" (first the age...)
    # TODO : maybe the genes should not be in the overview
display_names = column_name_display_name(df, 31, 520)

# ------------------------------
# Variable selection
# ------------------------------
# Dropdowns to select the variable for which we want basic information
# TODO : put the layout_dropdown in basic_graphs to a layout_utils, then use it here
variable_selection = html.Div(
        className="dropdown-sidebar-container",
        children=[
            dcc.Dropdown(
                id="attribute-dropdown",
                options=[
                    {"label": attr, "value": attr}
                    for attr in type_data_names
                ],
                value=type_data_names[0],       # As dictionary keys are not subscriptable, we keep a list name
                clearable=False,
            ),

            dcc.Dropdown(
                id="variable-dropdown",
                options=[
                    {"label": display_names[attr], "value": attr}
                    for attr in type_data[type_data_names[0]]
                ],
                value=type_data[type_data_names[0]][0],
                clearable=False,
            )
        ]
    )

# --------------------------
# Variable distribution
# --------------------------
def fig_distribution(type_attribute, column_name):
    if get_variable_kind(type_attribute, column_name) == "categorical":
        return fig_distribution_categorical(column_name)
    else:
        return fig_distribution_numerical(type_attribute, column_name)

def fig_distribution_numerical(type_attribute, column_name):
    fig = px.histogram(
        df,
        x=column_name,
        nbins=30,       # TODO : change that later
        labels={column_name: column_name},
    )
    xaxis_title = display_names[column_name] + " z-scores" if type_attribute == "mRNA Z-scores" else display_names[column_name]
    fig.update_layout(
        xaxis_title=xaxis_title,
        yaxis_title="Count",
        showlegend=False,
    )

    return fig

def fig_distribution_categorical(column_name):
    proportions = df[column_name].value_counts(normalize=True, dropna=False)

    categories = [str(value) for value in proportions.index]

    fig = px.bar(
        x=proportions.values,
        y=categories,
        orientation="h",
        labels={
            "x": "Proportion",
            "y": column_name,
        },
        text_auto=".1%",        # Display proportions on the bars
    )

    fig.update_layout(
        xaxis_title="Proportion",
        yaxis_title=display_names[column_name],
        xaxis_tickformat=".0%",
        xaxis_range=[0, 1],
        showlegend=False,
    )

    return fig

# --------------------------
# Variable statistics
# --------------------------
def get_stats(type_attribute, column_name):

    if get_variable_kind(type_attribute, column_name) == "categorical":
        return get_stats_clinical_categorical(column_name)
    else:
        return get_stats_numerical(column_name)


def get_stats_numerical(column_name):
    # No missing numerical values (the missing ones are imputed for ease of computation)
    stats_dict = {}
    column_vals = df[column_name]

    stats_dict["# Observations"] = len(column_vals)
    stats_dict["Mean"] = round(column_vals.mean(), 2)
    stats_dict["Median"] = round(column_vals.median(), 2)
    stats_dict["Standard deviation"] = round(column_vals.std(), 2)
    stats_dict["Skewness"] = round(column_vals.skew(), 2)
    stats_dict["Min"] = column_vals.min()
    stats_dict["Max"] = column_vals.max()
    stats_dict["Range"] = round(stats_dict["Max"] - stats_dict["Min"], 2)       # Floating-point precision can make 0.00..01 appears
    stats_dict["Q1"] = round(column_vals.quantile(q=0.25), 2)
    stats_dict["Q3"] = round(column_vals.quantile(q=0.75), 2)

    return stats_dict


def get_stats_clinical_categorical(column_name):
    stats_dict = {}
    column_vals = df[column_name]

    stats_dict["# Observations"] = len(column_vals)
    stats_dict["# Categories"] = len(column_vals.unique())
    stats_dict["Mode"] = ", ".join([str(mode_name) for mode_name in column_vals.mode().tolist()])
    stats_dict["Mode frequency"] = round((column_vals == stats_dict["Mode"][0]).sum() / stats_dict["# Observations"], 2)
    # TODO : number of missing values ?

    return stats_dict


def layout_stats():
    return html.Div(
        className="stats-container",
        children=[
            html.H3("Statistics"),
            html.Div(id="overview-stats"),  # Will be filled by the callback function
        ]
    )


# Variable overview : put together the variable selection, the statistics & the visualisation
def layout_variable_overview():
    return html.Div(
    className="variable-overview",
    children=[
        html.H3("Variable overview"),

        variable_selection,

        html.Div(
            className="overview-content",
            children=[
                html.Div(
                    className="histogram-container",
                    children=[
                        html.H4(
                            "Distribution",
                            id="histogram-title"
                        ),
                        dcc.Graph(
                            # Figure fixed by the callback
                            id="overview-graph",
                            className="graph-placeholder",
                            config={"displayModeBar": False},
                            style={"height": "280px", "width": "100%"},     # Width = 100% of the sidebar ; Fixed height
                        )
                    ]
                ),
            ]
        ),
        layout_stats(),
    ]
)

# ------------------------------------
# Callbacks
# ------------------------------------

# LINK SECOND DROPDOWN (column name) TO THE FIRST (type of attribute)
@callback(
    Output("variable-dropdown", "options"),
    Output("variable-dropdown", "value"),
    Input("attribute-dropdown", "value")
)
def update_variable_dropdown(selected_attribute):
    variables = type_data[selected_attribute]

    options = [
        {"label": display_names[variable], "value": variable}
        for variable in variables
    ]

    return options, variables[0]

# LINK THE SELECTED VARIABLE TO THE DISPLAYED STATISTICS & DISTRIBUTION
@callback(
    Output("overview-graph", "figure"),
    Output("overview-stats", "children"),
    Input("attribute-dropdown", "value"),
    Input("variable-dropdown", "value")
)
def update_variable_overview(selected_attribute, selected_variable):

    # Update distribution graph
    fig = fig_distribution(selected_attribute, selected_variable)

    # Update statistics
    stats = get_stats(selected_attribute, selected_variable)

    # Tr for Table Row
    # Td for Table Data cell
    stats_components = html.Table(
        [
            html.Tbody([
                html.Tr([
                    html.Td(label, className="stats-label"),
                    html.Td(str(value), className="stats-value")
                ])
                for label, value in stats.items()
            ])
        ],
        className="stats-table"
    )

    return fig, stats_components