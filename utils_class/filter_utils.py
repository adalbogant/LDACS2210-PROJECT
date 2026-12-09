
from utils_class.data_utils import DataUtils
import pandas as pd


class FilterManager:
    def __init__(self, data_utils: DataUtils):
        self.data = data_utils

    def apply_filters(self, filters, exclude=(), df=None):
        # Exclude : exclude the filtering for some columns
        # e.g. if we filter based on the graph for Cohort, we don't want that graph to be 
        if df is None:
            df = self.data.df
        mask = pd.Series(True, index=df.index)

        # Clinical categorical filters
        for column, values in filters.get("clinical", {}).items():
            if column in exclude or not values:
                continue
            # We transform to str because values coming from click on graph come as string (1 -> "1")
            mask &= df[column].astype(str).isin([str(v) for v in values])

        # Ranges (including min/max)
        for section in ("clinical_ranges", "mrna_ranges"):
            for column, bounds in filters.get(section, {}).items():
                if column in exclude:
                    continue
                mask &= df[column].between(bounds["min"], bounds["max"])
        
        # Mutation filters
        selected_genes = filters.get("genes", [])

        if selected_genes:
            mask &= (df[selected_genes] != "0").all(axis=1)  # We want patients with ALL mutations

        return df[mask]
