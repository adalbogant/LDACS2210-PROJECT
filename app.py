from dash import Dash, html, dcc, Input, Output, callback
import views.survival as survival, views.placeholder as placeholder, views.details as details
import views.clinical_profile as clinical_profile
import pandas as pd
from preprocessing.impute_missing_data import write_imputed_data

# Inspiration from https://github.com/plotly/dash-sample-apps/tree/main/apps/dash-financial-report 

FILEPATH = "data/METABRIC.csv"
FILEPATH_IMPUTED = "data/METABRIC_imputed.csv"

#### IMPORT DATASET WITH IMPUTED VALUES ####
try:
    df = pd.read_csv(FILEPATH_IMPUTED, low_memory=False)
except FileNotFoundError:
    write_imputed_data(FILEPATH, FILEPATH_IMPUTED)
    df = pd.read_csv(FILEPATH_IMPUTED)
df = df.copy() # To avoid warnings about fragmentation

app = Dash()
app.title = "METABRIC Dashboard"

# app.layout = html.Div(
#     [dcc.Location(id="url", refresh=False), html.Div(id="page-content")]
# )

# # Update page
# @app.callback(Output("page-content", "children"), [Input("url", "pathname")])
# def display_page(pathname):
#     if pathname == "/dash-metabric-dashboard/clinical-profile":
#         return clinical_profile.create_layout(app)
#     elif pathname == "/dash-metabric-dashboard/survival":
#         return survival.create_layout(app)
#     elif pathname =="/dash-metabric-dashboard/details":
#         return details.create_layout(app)
#     else:
#         return placeholder.create_layout(app)

# --------------------------------------------------
# DATA (temporary placeholders)
# --------------------------------------------------

clinical_attributes = df.columns[:31]
zscores = df.columns[31:520]
genes = df.columns[520:]


# --------------------------------------------------
# HEADER
# --------------------------------------------------

header = html.Div(
    className="header",
    children=[
        html.H2("METABRIC DASHBOARD"),

        html.Div(
            className="active-filters",
            children=[
                html.Span("Active filters :"),
                html.Div(
                    id="active-filters",
                    children=[
                        html.Span(
                            "No active filters",
                            className="empty-filters"
                        )
                    ]
                )
            ]
        ),

        html.Button(
            "ⓘ",
            id="info-button",
            className="info-button"
        )
    ]
)


# --------------------------------------------------
# SIDEBAR : VARIABLE OVERVIEW
# --------------------------------------------------

variable_overview = html.Div(
    className="variable-overview",
    children=[
        html.H3("Variable overview"),

        html.Div(
            className="dropdown-container",
            children=[
                dcc.Dropdown(
                    id="attribute-dropdown",
                    options=[
                        {"label": attr, "value": attr}
                        for attr in clinical_attributes
                    ],
                    value=clinical_attributes[0],
                    clearable=False,
                    placeholder="Clinical attribute"
                ),

                dcc.Dropdown(
                    id="variable-dropdown",
                    options=[
                        {"label": attr, "value": attr}
                        for attr in clinical_attributes
                    ],
                    value=clinical_attributes[0],
                    clearable=False,
                    placeholder="Select variable"
                )
            ]
        ),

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
                        html.Div(
                            id="overview-graph",
                            className="graph-placeholder"
                        )
                    ]
                ),

                html.Div(
                    className="stats-container",
                    children=[
                        html.H3("STATS"),
                        html.Div("Min : XXX"),
                        html.Div("Max : XXX"),
                        html.Div("Mean : XXX"),
                        html.Div("Std dev : XXX"),
                        html.Div("Median : XXX"),
                        html.Div("Mode : XXX"),
                    ]
                )
            ]
        )
    ]
)


# --------------------------------------------------
# SIDEBAR : MUTATED GENES
# --------------------------------------------------

gene_selector = html.Div(
    className="gene-selector",
    children=[
        html.H3("Mutated genes"),

        html.Div(
            className="gene-table-header",
            children=[
                html.Span("Gene"),
                html.Span("# mutations"),
                html.Span("# patients"),
                html.Span("Freq."),
            ]
        ),

        dcc.Checklist(
            id="gene-checklist",
            options=[
                {
                    "label": gene,
                    "value": gene
                }
                for gene in genes
            ],
            value=[],
            className="gene-checklist"
        )
    ]
)


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

sidebar = html.Aside(
    className="sidebar",
    children=[
        variable_overview,
        gene_selector
    ]
)


# --------------------------------------------------
# MAIN VISUALIZATION AREAS
# --------------------------------------------------

clinical_profile = html.Div(
    className="visualization-grid",
    children=[
        html.Div(
            className="visualization-card",
            children=[
                html.H3("Age distribution"),
                html.Div(id="age-graph", className="graph-placeholder")
            ]
        ),

        html.Div(
            className="visualization-card",
            children=[
                html.H3("PAM50 subtypes"),
                html.Div(id="pam50-graph", className="graph-placeholder")
            ]
        ),

        html.Div(
            className="visualization-card wide-card",
            children=[
                html.H3("Clinical characteristics"),
                html.Div(
                    id="clinical-graph",
                    className="graph-placeholder"
                )
            ]
        ),

        html.Div(
            className="visualization-card wide-card",
            children=[
                html.H3("Kaplan-Meier survival curves"),
                html.Div(id="km-graph", className="graph-placeholder")
            ]
        )
    ]
)


zscores = html.Div(
    className="visualization-grid",
    children=[
        html.Div(
            className="visualization-card wide-card",
            children=[
                html.H3("Z-score distributions"),
                html.Div(
                    id="zscores-graph",
                    className="graph-placeholder"
                )
            ]
        ),

        html.Div(
            className="visualization-card wide-card",
            children=[
                html.H3("Gene expression comparison"),
                html.Div(
                    id="expression-graph",
                    className="graph-placeholder"
                )
            ]
        )
    ]
)


# --------------------------------------------------
# DASHBOARD LAYOUT
# --------------------------------------------------

app.layout = html.Div(
    className="dashboard",
    children=[
        header,

        html.Div(
            className="dashboard-body",
            children=[
                sidebar,

                html.Main(
                    className="main-content",
                    children=[
                        dcc.Tabs(
                            id="dashboard-tabs",
                            value="clinical",
                            children=[
                                dcc.Tab(
                                    label="Clinical profile",
                                    value="clinical",
                                    children=clinical_profile
                                ),

                                dcc.Tab(
                                    label="Z-scores",
                                    value="zscores",
                                    children=zscores
                                )
                            ]
                        )
                    ]
                )
            ]
        )
    ]
)

if __name__ == "__main__":  
    app.run(debug=True)