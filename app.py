from dash import Dash, html, dcc
from clustering.clustering_workflow import ClusteringWorkflow
from dimensionality_reduction.pca_reduced_data_utils import PCAReducedDataUtils
from views.sidebar.overview import VariableOverviewVisualisation
from views.sidebar.mutation_tables import MutationTableVisualisation
from views.basic_graphs import BasicGraphsVisualisation
from views.zscores_views import ClusteringVisualisation
import callbacks.callbacks as cb
import callbacks.filtering as flt
import callbacks.clustering_callbacks as clust_cb
from utils_class.data_utils import DataUtils
from utils_class.layout_utils import LayoutUtils
from utils_class.general_utils import GeneralUtils
from utils_class.filter_utils import FilterManager


# ----------------------
# DATA
# ----------------------

FILEPATH = "data/METABRIC.csv"
FILEPATH_IMPUTED = "data/METABRIC_imputed.csv"

app = Dash()
app.title = "METABRIC Dashboard"

# Initialisations
general_utils = GeneralUtils()
data_and_utils = DataUtils(FILEPATH, FILEPATH_IMPUTED, general_utils=general_utils)
layout_utils = LayoutUtils(data_and_utils)
filter_manager = FilterManager(data_and_utils)
basic_graphs_views = BasicGraphsVisualisation(data_and_utils, layout_utils)
variable_overview_views = VariableOverviewVisualisation(data_and_utils, layout_utils)
mutation_table_view = MutationTableVisualisation(data_and_utils)
zscores_views = ClusteringVisualisation(data_and_utils, general_utils=general_utils)

# Clustering and dimensionality reduction
pca_reduction = PCAReducedDataUtils(data_and_utils)
clustering_workflow = ClusteringWorkflow(data_and_utils, pca_reduction)


# Callbacks
cb.register_basic_graphs_callbacks(basic_graphs_views.figure_maker, filter_manager)
cb.register_overview_callbacks(variable_overview_views, filter_manager)
clust_cb.register_clustering_callbacks(clustering_workflow, zscores_views, filter_manager)

# Filters
filters_store = dcc.Store(
                    id="active-filters",
                    data={
                        "clinical": {},
                        "clinical_ranges": {},
                        "mrna_ranges": {},
                        "genes": []
                    },
                    storage_type="memory"       # Filters kept during navigation between tabs
                )

# Filtering
flt.register_filter_callbacks(data_and_utils)

# --------------------------------------------------
# HEADER
# --------------------------------------------------

header = html.Div(
    className="header",
    children=[
        html.H2("METABRIC DASHBOARD"),

        html.Div(
            className="active-filters-banner",
            children=[
                html.Span("Active filters :"),
                html.Div(
                    id="active-filters-badges",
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
            parent_className="tabs-container",        # Global container (tabs + content)
            className="tabs-bar",            # Tabs (names)
            content_className="tabs-content",  # Content of a tab
            children=[
                dcc.Tab(
                    label="Variable overview",
                    value="overview",
                    className="tab",
                    selected_className="tab-selected",
                    children=html.Div(
                        className="sidebar-panel",
                        children=variable_overview_views.layout_variable_overview()
                    )
                ),
                dcc.Tab(
                    label="Mutated genes",
                    value="genes",
                    className="tab",
                    selected_className="tab-selected",
                    children=html.Div(
                        className="sidebar-panel",
                        children=mutation_table_view.layout_mutation_table()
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

        basic_graphs_views.layout_stacked_normalised_bar_chart(),
        basic_graphs_views.layout_boxplot(),
        basic_graphs_views.layout_kaplan_meier(),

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
        zscores_views.layout_2_scatter_2D("scatterplot-clustering-left", "scatterplot-clustering-right", 
                                          title_left=f"Cluster (TODO : how, which param?)", title_right=f"Right Cluster (TODO : how, which param?)"),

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
        filters_store,
        header,

        html.Div(
            className="dashboard-body",
            children=[

                html.Main(
                    className="main-content",
                    children=[
                        dcc.Tabs(
                            id="dashboard-tabs",
                            value="clinical",
                            parent_className="tabs-container",
                            className="tabs-bar",
                            content_className="tabs-content",
                            children=[
                                dcc.Tab(
                                    label="Clinical profile",
                                    value="clinical",
                                    className="tab",
                                    selected_className="tab-selected",
                                    children=html.Div(
                                        className="clinical-layout",
                                        children=[
                                            sidebar,
                                            html.Div(
                                                className="clinical-main",
                                                children=clinical_profile
                                            )
                                        ]
                                    )
                                ),

                                dcc.Tab(
                                    label="mRNA z-scores",
                                    value="zscores",
                                    className="tab",
                                    selected_className="tab-selected",
                                    children=html.Div(
                                        className="zscores-content",
                                        children=zscores
                                    )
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