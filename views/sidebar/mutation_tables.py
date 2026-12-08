from dash import html, dcc
from utils_class.data_utils import DataUtils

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

        for gene in self.data.df_genes:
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