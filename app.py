from dash import Dash, html, dcc, Input, Output, callback
import views.survival as survival, views.placeholder as placeholder, views.details as details
import views.clinical_profile as clinical_profile
from views.overview import variable_overview
import pandas as pd
from preprocessing.impute_missing_data import write_imputed_data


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

# TODO : remove
# sidebar = html.Aside(
#     className="sidebar",
#     # TODO : variable_overview est déjà un DIV donc je vois pas trop pourquoi ça marche mieux
#     children=[
#         dcc.Tab(
#             label="Variable overview",
#             value="overview",
#             className="sidebar-tab",
#             selected_className="sidebar-tab-selected",
#             children=html.Div(
#                 className="sidebar-panel",
#                 children=variable_overview
#             )
#         ),

#         dcc.Tab(
#             label="Mutated genes",
#             value="genes",
#             className="sidebar-tab",
#             selected_className="sidebar-tab-selected",
#             children=html.Div(
#                 className="sidebar-panel",
#                 children=gene_selector
#             )
#         )
#     ]
# )

sidebar = html.Aside(
    className="sidebar",
    children=[
        dcc.Tabs(
            id="sidebar-tabs",
            value="overview",
            parent_className="sidebar-tabs",        # Global container (tabs + content)
            className="sidebar-tab-bar",            # Tabs (names)
            content_className="sidebar-tab-content",  # Content of a tab
            children=[
                dcc.Tab(
                    label="Variable overview",
                    value="overview",
                    className="sidebar-tab",
                    selected_className="sidebar-tab-selected",
                    children=html.Div(
                        className="sidebar-panel",
                        children=variable_overview
                    )
                ),
                dcc.Tab(
                    label="Mutated genes",
                    value="genes",
                    className="sidebar-tab",
                    selected_className="sidebar-tab-selected",
                    children=html.Div(
                        className="sidebar-panel",
                        children=gene_selector
                    )
                )
            ]
        )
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