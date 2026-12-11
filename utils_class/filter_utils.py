
from utils_class.data_utils import DataUtils
import pandas as pd


class FilterManager:
    def __init__(self, data_utils: DataUtils):
        self.data = data_utils

    def attach_cluster_labels(self, df, labels_left=None, labels_right=None):
        if not labels_left and not labels_right:
            return df
        df = df.copy()
        pid_str = df["patient_id"].astype(str)
        for col, store in (("cluster_left", labels_left), ("cluster_right", labels_right)):
            if store and store.get("labels"):
                mapped = pid_str.map(store["labels"])
                # str si catégoriel (< 12 clusters), sinon numérique (colorbar continue)
                df[col] = mapped.astype(str) if store.get("categories") else mapped
        return df

    def apply_filters(self, filters, exclude=(), df=None, labels_left=None, labels_right=None):
        # Exclude : exclude the filtering for some columns
        # e.g. if we filter based on the graph for Cohort, we don't want that graph to be 
        if df is None:
            df = self.data.df
        df = self.attach_cluster_labels(df, labels_left, labels_right)
        mask = pd.Series(True, index=df.index)

        # Clinical categorical filters (inclusion)
        for column, values in filters.get("clinical", {}).items():
            if column in exclude or not values or column not in df.columns:
                continue
            # We transform to str because values coming from click on graph come as string (1 -> "1")
            mask &= df[column].astype(str).isin([str(v) for v in values])

        # Clinical categorical exclusions (ex: legend click on scatter plots)
        for column, values in filters.get("clinical_exclude", {}).items():
            if column in exclude or not values or column not in df.columns:
                continue
            mask &= ~df[column].astype(str).isin([str(v) for v in values])

        # Ranges (including min/max)
        for section in ("clinical_ranges", "mrna_ranges"):
            for column, bounds in filters.get(section, {}).items():
                if column in exclude or column not in df.columns:
                    continue
                mask &= df[column].between(bounds["min"], bounds["max"])
        
        # Mutation filters
        selected_genes = filters.get("genes", [])

        if selected_genes:
            mask &= (df[selected_genes] != "0").all(axis=1)  # We want patients with ALL mutations

        # Patient ID selection (lasso / box select)
        selected_patients = filters.get("patients", [])
        if selected_patients:
            mask &= df["patient_id"].isin(selected_patients)

        # Patient ID exclusion (ex: legend click on a cluster)
        excluded_patients = filters.get("excluded_patients", [])
        if excluded_patients:
            mask &= ~df["patient_id"].isin(excluded_patients)

        return df[mask] 
