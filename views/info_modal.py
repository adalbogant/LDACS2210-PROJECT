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
                            # TODO : Add the real user guide here
                            dcc.Markdown(
                                """
                                #### About this dashboard
                                Exploration tool for the **METABRIC** breast cancer dataset
                                (clinical attributes, mRNA z-scores, and gene mutations).

                                #### Clinical profile tab
                                - **Sidebar**: inspect variable distributions/stats and filter by mutated genes.
                                - **Cross-filtering**: click bars, boxplots or table rows to filter patients across all views.
                                - **Active filters**: remove any filter individually from the top banner.

                                #### mRNA z-scores tab
                                - Compare two **Dimensionality Reduction** views (PCA / t-SNE) side by side.
                                - Enable **Clustering** (K-Means, DBSCAN, Hierarchical) and inspect quality metrics
                                  (Silhouette, Davies-Bouldin, ARI, and $R_{NX}(K)$).
                                """
                            ),
                        ],
                    ),
                ],
            ),
        ],
    )