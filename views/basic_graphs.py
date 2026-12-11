from dash import html, dcc
import plotly.express as px
import plotly.graph_objects as go
import textwrap
from lifelines import KaplanMeierFitter
from utils_class.data_utils import DataUtils
from utils_class.layout_utils import LayoutUtils
from utils_class.general_utils import GeneralUtils

class BasicGraphsFigures():
    def __init__(self, data_utils: DataUtils, general_utils:GeneralUtils=None):
        self.data = data_utils
        self.general = GeneralUtils() if general_utils is None else general_utils

    def fig_stacked_normalised_bar_chart(self, df, column_x, column_color, barnorm, bargap=0.1):
        # barnorm : percent for normalised ; "" for real proportions
        label_legend = self.data.display_names.get(column_color, column_color)
        label_legend = "<br>".join(textwrap.wrap(label_legend, width=30))

        figure = px.histogram(df, x=column_x, color=column_color, barmode="stack", color_discrete_sequence=self.general.categorical_palette,
                                labels={column_color: label_legend})

        yaxis_title = "Percentage" if barnorm == "percent" else "Number of patients"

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
        label_legend = self.data.display_names.get(column_color, column_color)
        label_legend = "<br>".join(textwrap.wrap(label_legend, width=30))
        figure = px.box(df, x=column_x, y=column_y, color=column_color, color_discrete_sequence=self.general.categorical_palette,
                        labels={column_color: label_legend})

        figure.update_layout(
                xaxis_title=self.data.display_names.get(column_x, column_x),
                yaxis_title=self.data.display_names.get(column_y, column_y)
            )
        return figure

    def fig_kaplan_meier(self, df, column_color="npi_group", group_color_dict=None):
        if (group_color_dict is None):
            group_color_dict = self.data.group_colors(column_color, df=df)
        figure = go.Figure()
        kaplan_meier = KaplanMeierFitter()

        for group, color in group_color_dict.items():
            mask = df[column_color] == group
            time = df.loc[mask, "overall_survival_years"]
            event = df.loc[mask, "death_from_cancer"] == "Died of Disease"

            if len(time) == 0:
                continue

            kaplan_meier.fit(durations=time, event_observed=event, label=group)

            name = f"{group} (# patients={len(time)})"
            name = "<br>".join(textwrap.wrap(name, width=30))

            figure.add_trace(go.Scatter(
                        x=kaplan_meier.timeline,
                        y=kaplan_meier.survival_function_[group],
                        mode="lines",
                        name=name,
                        line=dict(color=color)
                    ))

        figure.update_layout(
            xaxis_title="Time (years)",
            yaxis_title="Probability of survival",
            yaxis=dict(range=[0, 1]),
        )

        return figure


class BasicGraphsVisualisation():
    def __init__(self, data_utils:DataUtils, layout_utils:LayoutUtils):
        self.data = data_utils
        self.layout = layout_utils
        self.figure_maker = BasicGraphsFigures(data_utils)

    def layout_stacked_normalised_bar_chart(self, column_x="cohort", column_color="pam50_+_claudin-low_subtype", barnorm="percent", bargap=0.1):
        # The radio name : type of barnorm
        barnorm_normalised_stacked = {"percent": "Normalised", "": "Absolute"}
        title = f"{"Normalised percentage" if barnorm == "percent" else "Number"} of patients by {self.data.display_names.get(column_x, column_x)},\
                     stacked by {self.data.display_names.get(column_color, column_color)}"
        return html.Div(
            className="visualization-card wide-card",
            children=[
                html.H3(title),
                html.Div(
                    className='parameters-stacked-normalised-bar-chart',
                    children=[
                        self.layout.layout_dropdown("barchart-xaxis-dropdown", self.data.clinical_categorical_attr, 
                                                    init_value=column_x, class_name="dropdown-main-window-container",
                                                    dropdown_title="X-axis variable"),
                        self.layout.layout_dropdown("barchart-color-dropdown", self.data.clinical_categorical_attr, init_value=column_color, 
                                                    class_name="dropdown-main-window-container",
                                                    dropdown_title="Y-axis variable"),
                        self.layout.layout_radio("normalized-stacked-radio", barnorm_normalised_stacked.keys(), 
                                                 display_names=barnorm_normalised_stacked, init_value=barnorm, 
                                                 inline=True, radio_title="Absolute count or proportions wrt category")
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
                    html.H3(f"Boxplot of {self.data.display_names.get(column_y, column_y)}\
                             according to {self.data.display_names.get(column_x, column_x)},\
                                  grouped by {self.data.display_names.get(column_color, column_color)}"),
                    html.Div(
                        className='parameters-stacked-normalised-bar-chart',
                        children=[
                            self.layout.layout_dropdown("boxplot-xaxis-dropdown", self.data.clinical_categorical_attr, 
                                                        class_name="dropdown-main-window-container", dropdown_title="X-axis variable"),
                            self.layout.layout_dropdown("boxplot-yaxis-dropdown", self.data.clinical_numerical_attr, 
                                                        class_name="dropdown-main-window-container", dropdown_title="Y-axis variable"),
                            self.layout.layout_dropdown("boxplot-color-dropdown", self.data.clinical_categorical_attr,
                                                         class_name="dropdown-main-window-container", dropdown_title="Coloring variable"),
                        ],
                    ),
                    dcc.Graph(
                        id="boxplot",
                        figure=self.figure_maker.fig_boxplot_categorical(self.data.df, column_x, column_y, column_color)
                    ),
                ]
            )

    def layout_kaplan_meier(self, column_color="npi_group", group_color_dict=None):
        group_name = self.data.display_names.get(column_color, (" ".join(column_color.split('_'))))
        # Certain clinical attributes does not make a lot of sense for filtering this view
        clinical_attributes = [attr for attr in self.data.df_extended_clinical_categorical_attr if (attr != "death_from_cancer" and attr != "overall_survival_months" and attr != "overall_survival")]

        return html.Div(
                className="visualization-card wide-card",
                children=[
                    html.H3(f"Kaplan-Meier curves for survival per {group_name}"),
                    html.Div(
                        className="parameter-kaplan-meier",
                        children=[
                            self.layout.layout_dropdown("kaplan-meier-group-dropdown", clinical_attributes, 
                                                        init_value=column_color, class_name="dropdown-main-window-container",
                                                        dropdown_title="Coloring variable")
                        ]
                    ),
                    dcc.Graph(
                        id="kaplan-meier",
                        figure=self.figure_maker.fig_kaplan_meier(self.data.df_extended_npi_groups, column_color, group_color_dict)
                    ),
                ]
            )