from dash import Dash, html, dcc, Input, Output, callback
import plotly.express as px
import pandas as pd
from utils import get_variable_kind, column_name_display_name, list_categorical_names, list_numerical_names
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

display_names = column_name_display_name(df, 31, 520)


# ------------------
# FIGURES
# ------------------
def fig_stacked_normalised_bar_chart(df, column_x, column_color, barnorm, bargap=0.1, display_names=display_names):
    # barnorm : percent for normalised ; "" for real proportions

    figure = px.histogram(df, x=column_x, color=column_color, barmode="stack", 
                          labels={column_color: display_names.get(column_color, column_color)})

    figure.update_layout(
        barnorm=barnorm,
        bargap=bargap,
        xaxis_title=display_names.get(column_x, column_x),
        yaxis_title="Proportions"
    )

    return figure

def fig_boxplot_categorical(df, column_x, column_y, column_color=None, display_names=display_names):
    figure = px.box(df, x=column_x, y=column_y, color=column_color, labels={column_color: display_names.get(column_color, column_color)})

    figure.update_layout(
            xaxis_title=display_names.get(column_x, column_x),
            yaxis_title=display_names.get(column_y, column_y)
        )
    return figure

# -----------------
# LAYOUTS
# -----------------
# TODO : put in a "layout_utils"
def layout_dropdown(id, options, display_names=display_names, init_value=None, class_name="dropdown-container"):
    return html.Div(
        className=class_name,
        children=[
            dcc.Dropdown(
                id=id,
                options=[
                    {"label": display_names.get(attr, attr), "value": attr}
                    for attr in options
                ],
                value=init_value if init_value is not None else options[0],
                clearable=False,
            ),
        ]
    )

def layout_radio(id, options, display_names=display_names, init_value=None, inline=False):
    return dcc.RadioItems(
        id=id,
        options = [
            {"label": display_names.get(attr, attr), "value":attr}
            for attr in options
        ],
        value=init_value if init_value is not None else options[0],
        inline=inline,
    )


def layout_stacked_normalised_bar_chart(df, column_x="cohort", column_color="pam50_+_claudin-low_subtype", barnorm="percent", bargap=0.1):
    # The radio name : type of barnorm
    # TODO : better name than proportion for when we represent to percentage (not normalised)
    barnorm_normalised_stacked = {"percent": "Normalised", "": "Proportion"}
    return html.Div(
        className="visualization-card wide-card",
        children=[
            html.Div(
                className='parameters-stacked-normalised-bar-chart',
                children=[
                    layout_dropdown("barchart-xaxis-dropdown", list_categorical_names(), class_name="dropdown-main-window-container"),
                    layout_dropdown("barchart-color-dropdown", list_categorical_names(), class_name="dropdown-main-window-container"),
                    layout_radio("normalized-stacked-radio", barnorm_normalised_stacked.keys(), display_names=barnorm_normalised_stacked, init_value="percent", inline=True)
                ],
            ),
            dcc.Graph(
                id="stacked-normalised-bar-chart",
                figure=fig_stacked_normalised_bar_chart(df, column_x, column_color, barnorm, bargap)
            ),
        ]
    )

def layout_boxplot(df, column_x="cohort", column_y="age_at_diagnosis", column_color="type_of_breast_surgery"):
    return html.Div(
            className="visualization-card wide-card",
            children=[
                html.Div(
                    className='parameters-stacked-normalised-bar-chart',
                    children=[
                        layout_dropdown("boxplot-xaxis-dropdown", list_categorical_names(), class_name="dropdown-main-window-container"),
                        layout_dropdown("boxplot-yaxis-dropdown", list_numerical_names(), class_name="dropdown-main-window-container"),
                        layout_dropdown("boxplot-color-dropdown", list_categorical_names(), class_name="dropdown-main-window-container"),
                    ],
                ),
                dcc.Graph(
                    id="boxplot",
                    figure=fig_boxplot_categorical(df, column_x, column_y, column_color)
                ),
            ]
        )

# --------------------
# Callbacks
# --------------------
@callback(
    Output('stacked-normalised-bar-chart', 'figure'),
    Input('barchart-xaxis-dropdown', 'value'),
    Input('barchart-color-dropdown', 'value'),
    Input('normalized-stacked-radio', 'value')
)
def update_stacked_normalised_bar_chart(xaxis_attr, color_attr, barnorm):
    return fig_stacked_normalised_bar_chart(df, xaxis_attr, color_attr, barnorm)

@callback(
    Output('boxplot', 'figure'),
    Input('boxplot-xaxis-dropdown', 'value'),
    Input('boxplot-yaxis-dropdown', 'value'),
    Input('boxplot-color-dropdown', 'value')
)
def update_boxplot(xaxis_attr, yaxis_attr, color_attr):
    return fig_boxplot_categorical(df, xaxis_attr, yaxis_attr, color_attr)
