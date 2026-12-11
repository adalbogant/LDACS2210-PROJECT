from dash import html, dcc
from utils_class.data_utils import DataUtils

class LayoutUtils():
    def __init__(self, data_utils:DataUtils):
        self.data = data_utils

    def layout_dropdown(self, id, options_list, init_value=None, display_names=None, dropdown_title="", class_name="dropdown-container",
                        multi=False, clearable=False):
        display_names = self.data.display_names if display_names is None else display_names
        return html.Div(
                className=class_name,
                children=[
                    html.Label(dropdown_title, className="control-label"),
                    dcc.Dropdown(
                        id=id,
                        options=[
                            {"label": display_names.get(attr, attr), "value": attr}
                            for attr in options_list
                        ],
                        value=init_value if init_value is not None else options_list[0],
                        clearable=clearable,
                        multi=multi
                    ),
                ]
            )

    def layout_radio(self, id, options, display_names=None, init_value=None, inline=False, radio_title=""):
        display_names = self.data.display_names if display_names is None else display_names
        return html.Div(
            children=[
                html.Label(radio_title, className="control-label"),
                dcc.RadioItems(
                    id=id,
                    options = [
                        {"label": display_names.get(attr, attr), "value":attr}
                        for attr in options
                    ],
                    value=init_value if init_value is not None else options[0],
                    inline=inline,
                    className="radio-container",
                    labelClassName="radio-label"
                )
            ]
        )

    def layout_checkbox(self, id, label, init_value = False):
        return dcc.Checklist(
            id = id,
            options=[{"label": label, "value":"enabled"}],
            value=["enabled"] if init_value else [],
            inline=True,
            className="checkbox-container"
        )

    def layout_slider(self, id, min_value, max_value, init_value, step, title="", marks=None):
        return html.Div(
            className="slider-container",
            children=[
                html.Label(title, className="control-label"),
                dcc.Slider(
                    id=id,
                    min=min_value,
                    max=max_value,
                    step=step,
                    value=init_value,
                    marks=marks,
                    tooltip={"placement": "bottom", "always_visible": True},
                ),
            ]
        )

    def layout_numeric_input(self, id, init_value, min_value=None, max_value=None, step=1, title=""):
        return html.Div(
            className="input-container",
            children=[
                html.Label(title, className="control-label"),
                dcc.Input(
                    id=id,
                    type="number",
                    value=init_value,
                    min=min_value,
                    max=max_value,
                    step=step,
                ),
            ]
        )


