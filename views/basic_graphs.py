from dash import html, dcc
import plotly.express as px
import plotly.graph_objects as go
import numpy as np
import pandas as pd
import textwrap
from lifelines import KaplanMeierFitter
from utils_class.data_utils import DataUtils
from utils_class.layout_utils import LayoutUtils
from utils_class.general_utils import GeneralUtils
from clustering.clustering_evaluator import ClusteringEvaluator

class BasicGraphsFigures():
    def __init__(self, data_utils: DataUtils, general_utils:GeneralUtils=None):
        self.data = data_utils
        self.general = GeneralUtils() if general_utils is None else general_utils

    def _empty_figure(self, message):
        figure = go.Figure()
        figure.add_annotation(text=message, xref="paper", yref="paper", x=0.5, y=0.5, xanchor="center", yanchor="middle", showarrow=False, font=dict(size=14),)
        figure.update_layout(
            xaxis=dict(visible=False, scaleanchor=None),
            yaxis=dict(visible=False, autorange=True),
            plot_bgcolor="white",
        )
        return figure

    def fig_stacked_normalised_bar_chart(self, df, column_x, column_color, barnorm, bargap=0.1):
        if df.empty or column_x not in df.columns or column_color not in df.columns:
            return self._empty_figure("No patients match the active filters")
        # barnorm : percent for normalised ; "" for real proportions
        label_legend = self.data.display_names.get(column_color, column_color)
        label_legend = "<br>".join(textwrap.wrap(label_legend, width=30))

        figure = px.histogram(df, x=column_x, color=column_color, barmode="stack", color_discrete_sequence=self.general.categorical_palette,
                                labels={column_color: label_legend})

        yaxis_title = "Percentage" if barnorm == "percent" else "Number of patients"

        figure.for_each_trace(lambda t: t.update(uid=str(t.name)))

        figure.update_layout(
            barnorm=barnorm,
            bargap=bargap,
            xaxis_title=self.data.display_names.get(column_x, column_x),
            yaxis_title=yaxis_title,
            legend=dict(uirevision=column_color)
        )
        if barnorm == "percent":
            figure.update_yaxes(ticksuffix="%")
    
        return figure

    def fig_boxplot_categorical(self, df, column_x, column_y, column_color=None):
        if df.empty or column_x not in df.columns or column_y not in df.columns or column_color not in df.columns:
            return self._empty_figure("No patients match the active filters")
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
        if df.empty or column_color not in df.columns:
            return self._empty_figure("No patients match the active filters")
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

    def fig_cramers_v_heatmap(self, df, columns):
        if df.empty or not columns or len(columns) < 2:
            error_msg = "No patients match the active filters" if df.empty else "Select at least 2 categorical attributes"
            return self._empty_figure(error_msg)

        matrix = ClusteringEvaluator.cramers_v_matrix(df, columns, binary_columns=self.data.df_genes)
        values = matrix.to_numpy()

        gene_set = set(self.data.df_genes)
        labels = [
            "<br>".join(
                textwrap.wrap(
                    f"Mutated {self.data.display_names.get(col, col).upper()}"
                    if col in gene_set
                    else self.data.display_names.get(col, col),
                    width=18,
                )
            )
            for col in columns
        ]
        # If a variable has a constant value after filtering => N/A
        text_labels = [
            ["N/A" if np.isnan(v) else f"{v:.2f}" for v in row]
            for row in values
        ]

        figure = px.imshow(
            values,
            x=labels,
            y=labels,
            zmin=0,
            zmax=1,     # Color according to this scale (i.e. avoid dark orange when the value is 0.1 because it's the largest value of the grid)
            color_continuous_scale=self.general.sequential_palette,
            aspect="equal",
        )

        figure.update_traces(
            text=text_labels,
            texttemplate="%{text}",
            hovertemplate="%{y} × %{x}<br>Cramér's V: %{text}<extra></extra>",
        )

        figure.update_layout(
            coloraxis_colorbar_title="Cramér's V",
            xaxis=dict(side="bottom", tickangle=-25),
            margin=dict(l=20, r=20, t=20, b=40),
        )
        return figure

    def fig_numerical_corr_heatmap(self, df, columns, method="spearman"):
        # Spearman for skewed data!! (mutation count, lymph nodes examined positive)
        if df.empty or not columns or len(columns) < 2:
            error_msg = "No patients match the active filters" if df.empty else "Select at least 2 numerical attributes"
            return self._empty_figure(error_msg)

        gene_set = set(self.data.df_genes)
        # Binarisation of selected mutated genes columns
        df_num = pd.DataFrame(
            {
                col: (df[col].astype(str) != "0").astype(int) if col in gene_set else df[col]
                for col in columns
            },
            index=df.index,
        )
        values = df_num.corr(method=method).to_numpy()

        labels = [
            "<br>".join(
                textwrap.wrap(
                    f"Mutated {self.data.display_names.get(col, col).upper()} (0/1)"
                    if col in gene_set
                    else self.data.display_names.get(col, col),
                    width=18,
                )
            )
            for col in columns
        ]
        text_labels = [
            ["N/A" if np.isnan(v) else f"{v:.2f}" for v in row]
            for row in values
        ]

        figure = px.imshow(
            values,
            x=labels,
            y=labels,
            zmin=-1,
            zmax=1,
            color_continuous_scale=self.general.diverging_palette,
            aspect="equal",
        )

        figure.update_traces(
            text=text_labels,
            texttemplate="%{text}",
            hovertemplate=f"%{{y}} × %{{x}}<br>{method.capitalize()} r: %{{text}}<extra></extra>",
        )

        figure.update_layout(
            coloraxis_colorbar_title=f"{method.capitalize()} r",
            xaxis=dict(side="bottom", tickangle=-25),
            margin=dict(l=20, r=20, t=20, b=40),
        )
        return figure


class BasicGraphsVisualisation():
    def __init__(self, data_utils:DataUtils, layout_utils:LayoutUtils):
        self.data = data_utils
        self.layout = layout_utils
        self.figure_maker = BasicGraphsFigures(data_utils)

    def layout_stacked_normalised_bar_chart(self, column_x="cohort", column_color="pam50_+_claudin-low_subtype", barnorm="", bargap=0.1):
        # The radio name : type of barnorm
        barnorm_normalised_stacked = {"": "Absolute", "percent": "Normalised"}
        title = f"{"Normalised percentage" if barnorm == "percent" else "Number"} of patients by {self.data.display_names.get(column_x, column_x)},\
                     stacked by {self.data.display_names.get(column_color, column_color)}"
        return html.Div(
            className="visualization-card wide-card",
            children=[
                html.H3(title, id="stacked-normalised-bar-chart-title"),
                html.Div(
                    className='parameters-stacked-normalised-bar-chart',
                    children=[
                        self.layout.layout_dropdown("barchart-xaxis-dropdown", self.data.clinical_categorical_attr, 
                                                    init_value=column_x, class_name="dropdown-main-window-container",
                                                    dropdown_title="X-axis variable"),
                        self.layout.layout_dropdown("barchart-color-dropdown", self.data.clinical_categorical_attr, init_value=column_color, 
                                                    class_name="dropdown-main-window-container",
                                                    dropdown_title="Coloring variable"),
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

    def layout_boxplot(self, column_x="type_of_breast_surgery", column_y="age_at_diagnosis", column_color="cancer_type_detailed"):
        return html.Div(
                className="visualization-card wide-card",
                children=[
                    html.H3(f"Boxplot of {self.data.display_names.get(column_y, column_y)}\
                             according to {self.data.display_names.get(column_x, column_x)},\
                                  grouped by {self.data.display_names.get(column_color, column_color)}",
                            id="boxplot-title"),
                    html.Div(
                        className='parameters-stacked-normalised-bar-chart',
                        children=[
                            self.layout.layout_dropdown("boxplot-xaxis-dropdown", self.data.clinical_categorical_attr,
                                                        init_value=column_x, 
                                                        class_name="dropdown-main-window-container", dropdown_title="X-axis variable"),
                            self.layout.layout_dropdown("boxplot-yaxis-dropdown", self.data.clinical_numerical_attr, 
                                                        init_value=column_y,
                                                        class_name="dropdown-main-window-container", dropdown_title="Y-axis variable"),
                            self.layout.layout_dropdown("boxplot-color-dropdown", self.data.clinical_categorical_attr,
                                                        init_value=column_color,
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
                    html.H3(f"Kaplan-Meier curves for survival per {group_name}", id="kaplan-meier-title"),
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

    def layout_cramers_v_heatmap(self, default_columns=None, max_attrs=5):
        if default_columns is None:
            default_columns = [
                "pam50_+_claudin-low_subtype",
                "er_status",
                "her2_status",
                "integrative_cluster",
            ]
        default_columns = default_columns[:max_attrs]

        return html.Div(
            className="visualization-card wide-card",
            children=[
                html.H3("Association between categorical attributes and gene mutation (Cramér's V)"),
                html.Div(
                    className="dropdown-container",
                    children=[
                        self.layout.layout_dropdown("cramers-heatmap-dropdown", self.data.clinical_categorical_attr, 
                                                    default_columns, dropdown_title=f"Categorical attributes (min 2, max {max_attrs})",
                                                    multi=True, clearable=True),
                    ],
                ),
                dcc.Graph(
                    id="cramers-v-heatmap",
                    figure=self.figure_maker.fig_cramers_v_heatmap(self.data.df, default_columns),
                ),
            ],
        )

    def layout_numerical_corr_heatmap(self, max_attrs=6):
        num_cols = [c for c in self.data.clinical_numerical_attr if c != "patient_id"]
        default_cols = num_cols[:max_attrs]

        return html.Div(
            className="visualization-card wide-card",
            children=[
                html.H3("Correlation between numerical clinical attributes and mutated genes (0/1)"),
                html.Div(
                    className="parameters-stacked-normalised-bar-chart",        # Same inner working
                    children=[
                        html.Div(
                            className="dropdown-container",
                            style={"flex": "1"},
                            children=[
                                self.layout.layout_dropdown("num-corr-dropdown", num_cols, default_cols,
                                                            dropdown_title=f"Numerical attributes (min 2, max {max_attrs})",
                                                            multi=True, clearable=True),
                            ],
                        ),
                        self.layout.layout_radio(
                            id="num-corr-method-radio",
                            options=["spearman", "pearson"],
                            display_names={"spearman": "Spearman", "pearson": "Pearson"},
                            init_value="spearman",
                            inline=True,
                            radio_title="Method",
                        ),
                    ],
                ),
                dcc.Graph(
                    id="numerical-corr-heatmap",
                    figure=self.figure_maker.fig_numerical_corr_heatmap(self.data.df, default_cols),
                ),
            ],
        )