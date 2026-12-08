from dash import html, dcc
from utils_class.data_utils import DataUtils

class LayoutUtils():
    def __init__(self, data_utils:DataUtils):
        self.data = data_utils

    def layout_dropdown(self, id, options_list, init_value=None, class_name="dropdown-container"):
        return html.Div(
                className=class_name,
                children=[
                    dcc.Dropdown(
                        id=id,
                        options=[
                            {"label": self.data.display_names.get(attr, attr), "value": attr}
                            for attr in options_list
                        ],
                        value=init_value if init_value is not None else options_list[0],
                        clearable=False,
                    ),
                ]
            )

    def layout_radio(self, id, options, display_names=None, init_value=None, inline=False):
        if display_names is None:
            display_names = self.data.display_names
        return dcc.RadioItems(
            id=id,
            options = [
                {"label": display_names.get(attr, attr), "value":attr}
                for attr in options
            ],
            value=init_value if init_value is not None else options[0],
            inline=inline,
        )


