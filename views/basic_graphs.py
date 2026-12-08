from dash import html, dcc
import plotly.express as px
from utils_class.data_utils import DataUtils
from utils_class.layout_utils import LayoutUtils


class BasicGraphsFigures():
    def __init__(self, data_utils: DataUtils):
        self.data = data_utils

    def fig_stacked_normalised_bar_chart(self, df, column_x, column_color, barnorm, bargap=0.1):
        # barnorm : percent for normalised ; "" for real proportions
    
        figure = px.histogram(df, x=column_x, color=column_color, barmode="stack", 
                                labels={column_color: self.data.display_names.get(column_color, column_color)})

        yaxis_title = "Percentage" if barnorm == "percent" else "Count"

        figure.update_layout(
            barnorm=barnorm,
            bargap=bargap,
            xaxis_title=self.data.display_names.get(column_x, column_x),
            yaxis_title=yaxis_title
        )
        if barnorm == "percent":
            figure.update_yaxes(ticksuffix="%")
    
        return figure

    def fig_boxplot_categorical(self, df, column_x, column_y, column_color=None):
        figure = px.box(df, x=column_x, y=column_y, color=column_color, labels={column_color: self.data.display_names.get(column_color, column_color)})

        figure.update_layout(
                xaxis_title=self.data.display_names.get(column_x, column_x),
                yaxis_title=self.data.display_names.get(column_y, column_y)
            )
        return figure

# TODO : maybe everything in the same class?
class BasicGraphsVisualisation():
    def __init__(self, data_utils:DataUtils, layout_utils:LayoutUtils):
        self.data = data_utils
        self.layout = layout_utils
        self.figure_maker = BasicGraphsFigures(data_utils)

    def layout_stacked_normalised_bar_chart(self, column_x="cohort", column_color="pam50_+_claudin-low_subtype", barnorm="percent", bargap=0.1):
        # The radio name : type of barnorm
        barnorm_normalised_stacked = {"percent": "Normalised", "": "Absolute"}
        return html.Div(
            className="visualization-card wide-card",
            children=[
                html.Div(
                    className='parameters-stacked-normalised-bar-chart',
                    children=[
                        self.layout.layout_dropdown("barchart-xaxis-dropdown", self.data.clinical_categorical_attr, init_value=column_x, class_name="dropdown-main-window-container"),
                        self.layout.layout_dropdown("barchart-color-dropdown", self.data.clinical_categorical_attr, init_value=column_color, class_name="dropdown-main-window-container"),
                        self.layout.layout_radio("normalized-stacked-radio", barnorm_normalised_stacked.keys(), display_names=barnorm_normalised_stacked, init_value=barnorm, inline=True)
                    ],
                ),
                dcc.Graph(
                    id="stacked-normalised-bar-chart",
                    figure=self.figure_maker.fig_stacked_normalised_bar_chart(self.data.df, column_x, column_color, barnorm, bargap)
                ),
            ]
        )

    def layout_boxplot(self, column_x="cohort", column_y="age_at_diagnosis", column_color="type_of_breast_surgery"):
        return html.Div(
                className="visualization-card wide-card",
                children=[
                    html.Div(
                        className='parameters-stacked-normalised-bar-chart',
                        children=[
                            self.layout.layout_dropdown("boxplot-xaxis-dropdown", self.data.clinical_categorical_attr, class_name="dropdown-main-window-container"),
                            self.layout.layout_dropdown("boxplot-yaxis-dropdown", self.data.clinical_numerical_attr, class_name="dropdown-main-window-container"),
                            self.layout.layout_dropdown("boxplot-color-dropdown", self.data.clinical_categorical_attr, class_name="dropdown-main-window-container"),
                        ],
                    ),
                    dcc.Graph(
                        id="boxplot",
                        figure=self.figure_maker.fig_boxplot_categorical(self.data.df, column_x, column_y, column_color)
                    ),
                ]
            )
