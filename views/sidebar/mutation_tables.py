from dash import Dash, html, dcc, Input, Output, callback
import plotly.express as px
import pandas as pd
from utils import get_variable_kind, column_name_display_name
from preprocessing.impute_missing_data import write_imputed_data
from utils_class.data_utils import DataUtils
from utils_class.layout_utils import LayoutUtils

class MutationTableData():
    def __init__(self, data_utils:DataUtils):
        self.data = data_utils

    # Get mutation statistics (total number of mutation, number of concerned patients, frequency)
    def get_gene_stats(self, gene):
        column_vals = self.data.df[gene]

        # Get a list of the number of mutations of this gene for each patient, than sum
        n_mutations = column_vals.apply(
            lambda value: len(str(value).split()) if value != '0' else 0
        ).sum()
        number_patients = (column_vals != '0').sum()
        # number_patients = len(df[(column_vals != '0')]) TODO remove
        frequency = number_patients / len(column_vals)

        return {
            "n_mutations": n_mutations,
            "n_patients": number_patients,
            "frequency": frequency
        }

class MutationTableVisualisation():
    def __init__(self, data_utils):
        self.data = data_utils
        self.mutation_data = MutationTableData(data_utils)


    def get_gene_options(self):
        options = []

        for gene in genes:
            stats = self.mutation_data.get_gene_stats(gene)

            label = html.Div(
                className="gene-row",
                children=[
                    html.Span(self.data.display_names[gene], className="gene-name"),
                    html.Span(
                        str(stats["n_mutations"]),
                        className="gene-mutations"
                    ),
                    html.Span(
                        str(stats["n_patients"]),
                        className="gene-patients"
                    ),
                    html.Span(
                        f'{stats["frequency"]:.1%}',
                        className="gene-frequency"
                    )
                ]
            )

            options.append({
                "label": label,
                "value": gene
            })

        return options


    def layout_mutation_table(self):
        return html.Div(
            className="gene-selector",
            children=[
                html.H3("Mutated genes"),

                html.Div(
                    className="gene-table-header",
                    children=[
                        html.Span(""),  # Checkbox column ; to handle alignment between the header (here) and the checkboxes
                        html.Span("Gene"),
                        html.Span("# mutations"),
                        html.Span("# patients"),
                        html.Span("Freq."),
                    ]
                ),

                dcc.Checklist(
                    id="gene-checklist",
                    options=self.get_gene_options(),
                    value=[],
                    className="gene-checklist"
                )
            ]
        )
    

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

genes = df.columns[520:]
display_names = column_name_display_name(df, 31, 520)



# Get mutation statistics (total number of mutation, number of concerned patients, frequency)
def get_gene_stats(gene):
    column_vals = df[gene]

    # Get a list of the number of mutations of this gene for each patient, than sum
    n_mutations = column_vals.apply(
        lambda value: len(str(value).split()) if value != '0' else 0
    ).sum()
    number_patients = (column_vals != '0').sum()
    # number_patients = len(df[(column_vals != '0')]) TODO remove
    frequency = number_patients / len(column_vals)

    return {
        "n_mutations": n_mutations,
        "n_patients": number_patients,
        "frequency": frequency
    }

# Generate the rows of the checklist (one per gene)
def get_gene_options():
    options = []

    for gene in genes:
        stats = get_gene_stats(gene)

        label = html.Div(
            className="gene-row",
            children=[
                html.Span(display_names[gene], className="gene-name"),
                html.Span(
                    str(stats["n_mutations"]),
                    className="gene-mutations"
                ),
                html.Span(
                    str(stats["n_patients"]),
                    className="gene-patients"
                ),
                html.Span(
                    f'{stats["frequency"]:.1%}',
                    className="gene-frequency"
                )
            ]
        )

        options.append({
            "label": label,
            "value": gene
        })

    return options

# -------------------
# Mutation table
# -------------------
# Display : Gene, total number of mutation of this gene (the gene can be mutated multiple time), the number of patients having a mutation of the gene, the frequency of mutation

mutation_table = html.Div(
    className="gene-selector",
    children=[
        html.H3("Mutated genes"),

        html.Div(
            className="gene-table-header",
            children=[
                html.Span(""),  # Checkbox column ; to handle alignment between the header (here) and the checkboxes
                html.Span("Gene"),
                html.Span("# mutations"),
                html.Span("# patients"),
                html.Span("Freq."),
            ]
        ),

        dcc.Checklist(
            id="gene-checklist",
            options=get_gene_options(),
            value=[],
            className="gene-checklist"
        )
    ]
)