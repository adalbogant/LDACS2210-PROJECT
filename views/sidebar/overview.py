from dash import html, dcc
import plotly.express as px
import textwrap
from utils_class.data_utils import DataUtils
from utils_class.layout_utils import LayoutUtils
from utils_class.general_utils import GeneralUtils


class VariableOverviewFigures():
    def __init__(self, data_utils:DataUtils, general_utils:GeneralUtils=None):
        self.data = data_utils
        self.general = GeneralUtils() if general_utils is None else general_utils


    def fig_distribution(self, df, type_attribute, column_name):
        if self.data.get_variable_kind(type_attribute, column_name) == "categorical":
            return self.fig_distribution_categorical(df, column_name)
        else:
            return self.fig_distribution_numerical(df, type_attribute, column_name)

    def fig_distribution_numerical(self, df, type_attribute, column_name):
        fig = px.histogram(
            df,
            x=column_name,
            nbins=30,       # TODO : change that later
            labels={column_name: column_name},  # TODO :display names here ?
            color_discrete_sequence=self.general.categorical_palette,
        )
        xaxis_title = self.data.display_names[column_name] + " z-scores" if type_attribute == "mRNA z-scores" else self.data.display_names[column_name]
        fig.update_layout(
            xaxis_title=xaxis_title,
            yaxis_title="Number of patients",
            showlegend=False,
            dragmode="select",
            selectdirection="h"
        )

        return fig

    def fig_distribution_categorical(self, df, column_name):
        proportions = df[column_name].value_counts(normalize=True, dropna=False)

        categories = [str(value) for value in proportions.index]
        wrapped_categories = ["<br>".join(textwrap.wrap(label, width=20)) for label in categories]
        # Estimate the number of lines needed for each category
        number_of_lines = [
            label.count("<br>") + 1
            for label in wrapped_categories
        ]

        fig = px.bar(
            x=proportions.values,
            y=categories,
            orientation="h",
            labels={
                "x": "Proportion",
                "y": self.data.display_names.get(column_name, column_name),
            },
            text_auto=".1%",        # Display proportions on the bars
            color_discrete_sequence=self.general.categorical_palette,      # Color added for redundancy ; TODO : needed?
        )

        # Update the yaxis to have line break when column names are too long
        fig.update_yaxes(
            tickmode="array",
            tickvals=categories,
            ticktext=wrapped_categories,
            automargin=True,
        )


        fig.update_layout(
            xaxis_title="Proportion",
            yaxis_title=self.data.display_names.get(column_name, column_name),
            xaxis_tickformat=".0%",
            xaxis_range=[0, 1],
            showlegend=False,
            height = max(280, 15 * sum(number_of_lines) + 100),
            margin=dict(l=20, r=20, t=10, b=50),
        )

        return fig

    def get_stats(self, df, type_attribute, column_name):
        if df.empty:
            return {"# Observations" : 0}
        if self.data.get_variable_kind(type_attribute, column_name) == "categorical":
            return self.get_stats_clinical_categorical(df, column_name)
        else:
            return self.get_stats_numerical(df, column_name)


    def get_stats_numerical(self, df, column_name):
        # No missing numerical values (the missing ones are imputed for ease of computation)
        stats_dict = {}
        column_vals = df[column_name]

        stats_dict["# Observations"] = len(column_vals)
        stats_dict["Mean"] = round(column_vals.mean(), 2)
        stats_dict["Median"] = round(column_vals.median(), 2)
        stats_dict["Standard deviation"] = round(column_vals.std(), 2)
        stats_dict["Skewness"] = round(column_vals.skew(), 2)
        stats_dict["Min"] = column_vals.min()
        stats_dict["Max"] = column_vals.max()
        stats_dict["Range"] = round(stats_dict["Max"] - stats_dict["Min"], 2)       # Floating-point precision can make 0.00..01 appears
        stats_dict["Q1"] = round(column_vals.quantile(q=0.25), 2)
        stats_dict["Q3"] = round(column_vals.quantile(q=0.75), 2)

        return stats_dict


    def get_stats_clinical_categorical(self, df, column_name):
        stats_dict = {}
        column_vals = df[column_name]

        stats_dict["# Observations"] = len(column_vals)
        stats_dict["# Categories"] = len(column_vals.unique())
        stats_dict["Mode"] = ", ".join([str(mode_name) for mode_name in column_vals.mode().tolist()])
        stats_dict["Mode frequency"] = round((column_vals == column_vals.mode()[0]).sum() / stats_dict["# Observations"], 2)
        # TODO : number of missing values ?

        return stats_dict

    

class VariableOverviewVisualisation():
    def __init__(self, data_utils:DataUtils, layout_utils:LayoutUtils):
        self.data = data_utils
        self.layout = layout_utils
        self.figure_maker = VariableOverviewFigures(data_utils)

        self.default_type_data = "Clinical attributes"
        self.default_column_name = "age_at_diagnosis"

    def layout_variable_selection(self, class_name="dropdown-sidebar-container"):
        # TODO : maybe add support for the genes (idk what to visualise tho / how to visualise the possible mutation for a gene)
        return html.Div(
            className=class_name,
            children=[
                self.layout.layout_dropdown("attribute-dropdown", 
                                            options_list=self.data.type_data_names[:2],
                                            init_value=self.default_type_data,
                                            dropdown_title="Type of attributes"),
                self.layout.layout_dropdown("variable-dropdown", 
                                            options_list=self.data.df_type_data_dict[self.default_type_data],
                                            init_value=self.default_column_name,
                                            dropdown_title="Variable"),
            ]
        )

    def layout_stats_table(self, stats):
        # Tr for Table Row
        # Td for Table Data cell
        return html.Table(
            [
                html.Tbody([
                    html.Tr([
                        html.Td(label, className="stats-label"),
                        html.Td(str(value), className="stats-value")
                    ])
                    for label, value in stats.items()
                ])
            ],
            className="stats-table"
        )


    # Variable overview : put together the variable selection, the statistics & the visualisation
    def layout_variable_overview(self):
        return html.Div(
        className="variable-overview",
        children=[
            html.H3("Variable overview"),

            self.layout_variable_selection(),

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
                            dcc.Graph(
                                # Figure fixed by the callback
                                id="overview-graph",
                                className="graph-placeholder",
                                config={"displayModeBar": False},
                                style={"width": "100%"},     # Width = 100% of the sidebar ; Fixed height
                            )
                        ]
                    ),
                ]
            ),
            html.Div(
                className="stats-container",
                children=[
                    html.H3("Statistics"),
                    html.Div(id="overview-stats", children=[
                        self.layout_stats_table(self.figure_maker.get_stats(self.data.df, self.default_type_data, self.default_column_name))
                    ]),  # Will be filled by the callback function
                ]
            ),
        ]
    )