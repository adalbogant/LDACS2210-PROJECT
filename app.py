from dash import Dash, html, dcc, Input, Output, callback
import views.survival as survival, views.placeholder as placeholder, views.details as details
import views.clinical_profile as clinical_profile
from views.sidebar.overview import layout_variable_overview
from views.sidebar.mutation_tables import mutation_table
from views.basic_graphs import layout_stacked_normalised_bar_chart, layout_boxplot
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
# SIDEBAR
# --------------------------------------------------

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
                        children=layout_variable_overview()
                    )
                ),
                dcc.Tab(
                    label="Mutated genes",
                    value="genes",
                    className="sidebar-tab",
                    selected_className="sidebar-tab-selected",
                    children=html.Div(
                        className="sidebar-panel",
                        children=mutation_table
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

        layout_stacked_normalised_bar_chart(df),
        layout_boxplot(df),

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