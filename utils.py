from dash import html, dcc
# TODO : garbage file ; to remove

def list_categorical_names():
    return [
        "type_of_breast_surgery",
        "cancer_type",
        "cancer_type_detailed",
        "cellularity",
        "chemotherapy",
        "pam50_+_claudin-low_subtype",
        "cohort",
        "er_status_measured_by_ihc",
        "er_status",
        "neoplasm_histologic_grade",    # Labelled by a number, but categorical nonetheless (Grade 1 -> 2 != Grade 2 -> 3)
        "her2_status_measured_by_snp6",
        "her2_status",
        "tumor_other_histologic_subtype",
        "hormone_therapy",
        "inferred_menopausal_state",
        "integrative_cluster",
        "primary_tumor_laterality",
        "oncotree_code",
        "overall_survival",
        "pr_status",
        "radio_therapy",
        "3-gene_classifier_subtype",
        "tumor_stage",
        "death_from_cancer"
    ]

def list_numerical_names():
    return [
        "patient_id",   # TODO : maybe remove, it is not relevant
        "age_at_diagnosis",
        "lymph_nodes_examined_positive",
        "mutation_count",
        "nottingham_prognostic_index",
        "overall_survival_months",
        "tumor_size",
    ]

# Return, for a column name of the dataset (clinical attributes only), if it is categorical or numerical
def get_clinical_attribute_clinical_numerical(column_name):
    categorical_names = list_categorical_names()

    numerical_names = list_numerical_names()

    if column_name in categorical_names:
        return "categorical"
    elif column_name in numerical_names:
        return "numerical"
    else:
        return "neither"

def get_variable_kind(type_attribute, column_name):
    if type_attribute == "Clinical attributes":
        return get_clinical_attribute_clinical_numerical(column_name)

    elif type_attribute == "mRNA z-scores":
        return "numerical"

    elif type_attribute == "Gene Mutations":
        return "categorical"

    raise ValueError(f"Unknown attribute type: {type_attribute}")

def column_name_display_name(df, last_clinical, last_zscores):
    display_names = {col_name: col_name for col_name in df.columns}

    for clinical_attribute in df.columns[:last_clinical]:
        # Split on '_', join with ' ' and capitalize the first letter
        display_names[clinical_attribute] = (" ".join(clinical_attribute.split("_"))).capitalize()
    for gene_mut in df.columns[last_zscores:]:
        # Remove the suffix _mut to the gene
        display_names[gene_mut] = gene_mut.split("_")[0]

    return display_names

COLOR_PRIMARY_DARK = "#61C9A8"
COLOR_SECONDARY_DARK = "#A53860"

# Inspiration from https://github.com/plotly/dash-sample-apps/tree/main/apps/dash-financial-report 
def Header(app):
    # Br : break line
    return html.Div([get_header(app), html.Br([]), get_menu()], className="main-header")

def get_header(app):
    header = html.Div([
        html.H2(app.title, className="header-title")
    ], className="header-row")
    return header


# def get_header(app):
#     header = html.Div(
#         [
#             html.Div(
#                 [
#                     html.A(
#                         html.Img(
#                             src=app.get_asset_url("dash-financial-logo.png"),
#                             className="logo",
#                         ),
#                         href="https://plotly.com/dash",
#                     ),
#                     html.A(
#                         html.Button(
#                             "Enterprise Demo",
#                             id="learn-more-button",
#                             style={"margin-left": "-10px"},
#                         ),
#                         href="https://plotly.com/get-demo/",
#                     ),
#                     html.A(
#                         html.Button("Source Code", id="learn-more-button"),
#                         href="https://github.com/plotly/dash-sample-apps/tree/main/apps/dash-financial-report",
#                     ),
#                 ],
#                 className="row",
#             ),
#             html.Div(
#                 [
#                     html.Div(
#                         [html.H5("Calibre Financial Index Fund Investor Shares")],
#                         className="seven columns main-title",
#                     ),
#                     html.Div(
#                         [
#                             dcc.Link(
#                                 "Full View",
#                                 href="/dash-financial-report/full-view",
#                                 className="full-view-link",
#                             )
#                         ],
#                         className="five columns",
#                     ),
#                 ],
#                 className="twelve columns",
#                 style={"padding-left": "0"},
#             ),
#         ],
#         className="row",
#     )
#     return header

# Tabs to display under the header (different types of visualization)
def get_menu():
    menu = html.Div(
        [
            dcc.Link(
                "Overview",
                href="/dash-metabric-dashboard/",
                className="tab",
            ),
            dcc.Link(
                "Survival",
                href="/dash-metabric-dashboard/survival",
                className="tab",
            ),
            dcc.Link(
                "Clinical profile",
                href="/dash-metabric-dashboard/clinical-profile",
                className="tab"
            ),
            dcc.Link(
                "Details",
                href="/dash-metabric-dashboard/details",
                className="tab"
            )
        ],
        className="row all-tabs",
    )
    return menu
