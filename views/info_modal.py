from dash import html, dcc


def layout_info_modal():
    return html.Div(
        id="info-modal",
        className="info-modal",
        style={"display": "none"},
        children=[
            # Semi transparent background
            html.Div(
                id="info-modal-backdrop",
                className="info-modal-backdrop",
            ),
            # Centered popup window
            html.Div(
                className="info-modal-dialog",
                children=[
                    html.Div(
                        className="info-modal-header",
                        children=[
                            html.H3("METABRIC Dashboard - User Guide"),
                            html.Button(
                                "x",
                                id="info-modal-close",
                                className="info-modal-close",
                                title="Close",
                            ),
                        ],
                    ),
                    html.Div(
                        className="info-modal-body",
                        children=[
                            dcc.Markdown(
                                """
# Dataset
This software was designed to help explore the METABRIC dataset, containing information about breast cancer patients. The dataset contains 31 clinical attributes, 489 mRNA z-score values and 173 indications of gene mutations.

# General structure
The app is divided in two tabs:
1. The clinical profile
2. The mRNA z-scores visualisation
To switch between them, tap on the wanted tab's name under the title banner.

# Clinical profile
This tab allows to explore the different clinical attributes of the dataset. The available visualisations are the following:

### Bar chart (normalised or absolute)
This bar chart aims to illustrate the proportion of a categorical clinical attribute in the dataset, grouped by another categorical clinical attribute. Two dropdown selectors allow to change the x-axis variable as well as the coloring variable. Choosing between _Normalised_ and _Absolute_ updates the figure to highlight either the proportion of the coloring variable inside the x-axis variable (and each x-axis variable goes to 100%), or the absolute count (number of patients) of the x-axis variable.
Clicking on an item of the legend makes it disappear in the graph it belongs to (without updating other plots) ; this is true for the box plot and the Kaplan-Meier curves.

### Box plot
The y-axis of the box plot is customizable with a numerical clinical attribute, while the x-axis and the coloring variable are customizable with a categorical clinical attribute.

### Kaplan-Meier curves
Kaplan-Meier curves represent the evolution of the probability of survival over time, showed on the x-axis. The curves for different groups can be represented. The most natural group to represent is the NPI index, as it should represent the survival, but it can be set to another categorical clinical attribute with the dropdown selector.

### Cramér's V
The Cramér's V represents the association between different categorical clinical attributes and the presence of a mutation on a gene; the one displayed can be changed with the dropdown selector, with an upper bound of 5 at a time.
Cramér's V shows the association, but not the correlation (as it is undefined for categorical variables); it is unidirectional.

### Correlation heatmap
The correlation between numerical clinical attributes and presence of mutation of a gene can be shown in the form of a heatmap. The maximum number of simultaneous displayed variables is 6, as it is the number of numerical clinical attributes. The method of computation of the correlation can be switched from Spearman to Pearson (the first one handles outliers and skewness better than the latter).

### Sidebar
The sidebar has two tabs:
1. **The variable overview**:
rapid view of any clinical variable or mRNA z-score. The type (clinical or z-score) and the value can be chosen in the dropdown selectors. A histogram or bar chart is offered, based on the type of variable (categorical or numerical), as well as some statistics underneath the figure.
2. **The gene mutations list**:
genes concerned by a mutation, as well as the number of mutations and concerned patients (the former can be greater than the latter as one patient can have multiple mutations on the same gene), and the percentage of concerned patients.

# mRNA z-scores visualisations
This tab offers a 2D visualisation of the mRNA z-scores in a scatter plot. The graph can be configured:
1. The coloring can be done according to a categorical clinical attribute. For that, do not check `Clustering ?` and select the wanted variable with the dropdown selector.
2. The coloring can be done according to the output labels of a clustering algorithm. To enable clustering, check `Clustering ?`. When clustering is enabled, options will appear to allow to choose between different clustering algorithms and their parameters.
    1. The clustering algorithm is applied on z-scores already reduced by a PCA. The percentage of explained variance for said PCA can be set with the slider.
    2. The clustering algorithm can be selected.
    3. The parameters for the chosen algorithm can be configured.
3. The dimensionality reduction algorithm used to map the mRNA z-scores to 2D can be chosen. Note that for t-SNE, the tick values on the perplexity slider can be precomputed, and will be precomputed during the first run; thus during the first run (before the appropriate files are created) and for values not indicated by a tick, the load time will be longer. To learn how to precompute before running the program, check the ``README.md``.

The scatter plot on the left and on the right are identical; they serve the purpose of easy comparison between different settings.

Under the plots are some metrics about the quality of clustering (silhouette score and Davies-Bouldin index) and of dimensionality reduction (R_NX(K)).

# Filters
The first way to filter the different plots is to use the sidebar. In a histogram, a range of values can be chosen by select-swiping on the figure. In a bar chart, clicking on the bar for the wanted categories adds them to the filter. The figure from which the filtering has been done will not be updated, to allow for quick modification of the applied filter. In the gene list, genes can be selected to display only patients with at least one mutation for each of those genes.

The filters are applied to every graph, except from the graph used to filter (e.g. if an age range is selected on the age histogram, the age histogram is not modified), but including the scatter plots in the second tab.

The second way to add filters is to remove values from the legend in the mRNA z-scores tab by clicking on them in the legend. This updates all the graphs. 

The last way is to select points in the scatter plot (with the lasso or box tool).

The active filters are displayed in the title banner.

To remove a filter, click on the cross next to the filter description in the title banner.

# Details
## Dealing with missing values
The missing values in the following columns have been imputed with the mode: 
- type_of_breast_surgery
- cancer_type_detailed
- cellularity
- er_status_measured_by_ihc
- neoplasm_histologic_grade
- tumor_other_histologic_subtype
- oncotree_code

They are categorical attributes with less than 5% of the data missing.

For the following columns, a new category `UNKNOWN` has been added:
- primary_tumor_laterality
- 3-gene_classifier_subtype
- tumor_stage

They are categorical attributes with more than 5% of missing values.

For the tumor size, as it is a numerical attribute with 1% of missing values, it has been imputed with the median.

The missing mutation counts have been computed based on the mutation data; they are all 0.
                                """
                            ),
                        ],
                    ),
                ],
            ),
        ],
    )