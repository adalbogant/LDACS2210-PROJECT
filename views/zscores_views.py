from dash import html, dcc
import plotly.express as px
import textwrap

from utils_class.data_utils import DataUtils
from utils_class.layout_utils import LayoutUtils

class ClusteringFigures():
    def __init__(self, data_utils:DataUtils):
        self.data = data_utils     # Will be used for color sequences

    def fig_scatter_2d(self, X_2d, color_values, color_label, xaxis_title="x", yaxis_title="y", title=None):

        label_legend = self.data.display_names.get(color_label, color_label)
        label_legend = "<br>".join(textwrap.wrap(label_legend, width=30))

        figure = px.scatter(x=X_2d[:, 0], y=X_2d[:, 1], color=color_values, color_discrete_sequence=self.data.categorical_palette)

        figure.update_layout(
            xaxis_title=xaxis_title,
            yaxis_title=yaxis_title,
            title=title,
            legend_title_text=label_legend
        )

        return figure

class ClusteringVisualisation():
    def __init__(self, data_utils:DataUtils):
        self.data = data_utils
        self.layout = LayoutUtils(data_utils)
        self.figure_maker = ClusteringFigures(data_utils)

    # TODO : designer les dropdowns sur le côté

    # TODO : remove this function, the parameters have to go
    def layout_scatter_2d(self, figure_id, X_2d, color_values, color_label, xaxis_title="x", yaxis_title="y", title=None):
        return html.Div(
                    className="visualization-card wide-card",
                    children=[
                        html.H3(title),
                        html.Div(
                            children=[self.layout.layout_dropdown("underlaying-variance-dropdown", [0.3, 0.5, 0.7], init_value=0.5),
                            "TODO : insert dropdowns"
                            ]
                        ),
                        dcc.Graph(
                            id=figure_id,
                            figure=self.figure_maker.fig_scatter_2d(X_2d, color_values, color_label, xaxis_title, yaxis_title, title)
                        ),
                    ]
                )

    def layout_scatter_2d(self, figure_id, title="mRNA z-scores"):
        return html.Div(
                    className="visualization-card wide-card",
                    children=[
                        html.H3(title),
                        html.Div(
                            children=[self.layout.layout_dropdown("underlaying-variance-dropdown", [0.3, 0.5, 0.7], init_value=0.5),
                            "TODO : insert dropdowns"
                            ]
                        ),
                        dcc.Graph(
                            id=figure_id,
                            figure={}
                        ),
                    ]
                )


