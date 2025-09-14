# src/cleaning.py
import pandas as pd
import numpy as np

def df_stats(df: pd.DataFrame):
    stats = pd.DataFrame({
        "dtype": df.dtypes.astype(str),
        "missing (%)": df.isna().mean() * 100,
        "unique_values": df.nunique()
    })
    return stats


def suggest_improvements(df: pd.DataFrame):
    suggestions = []

    missing_cols = df.columns[df.isna().any()].tolist()
    if missing_cols:
        suggestions.append({
            "id": "fill_missing",
            "label": f"Fill missing values in: {missing_cols}",
            "columns": missing_cols,
            "default": True
        })

    if df.duplicated().any():
        suggestions.append({
            "id": "drop_duplicates",
            "label": "Drop duplicate rows",
            "default": True
        })

    return suggestions


def apply_cleaning_pipeline(df: pd.DataFrame, options: dict):
    log = []
    before_stats = df_stats(df)

    cleaned_df = df.copy()

    if options.get("fill_missing"):
        cols = options.get("fill_missing_cols", [])
        for c in cols:
            if cleaned_df[c].dtype in [np.float64, np.int64]:
                cleaned_df[c].fillna(cleaned_df[c].median(), inplace=True)
                log.append({"step": "fill_missing", "method": "median", "details": f"{c}"})
            else:
                cleaned_df[c].fillna("missing", inplace=True)
                log.append({"step": "fill_missing", "method": "constant=missing", "details": f"{c}"})

    if options.get("drop_duplicates"):
        before = len(cleaned_df)
        cleaned_df.drop_duplicates(inplace=True)
        after = len(cleaned_df)
        log.append({"step": "drop_duplicates", "method": "drop", "details": f"Removed {before - after} rows"})

    if options.get("normalize_colnames"):
        cleaned_df.columns = [c.strip().lower().replace(" ", "_") for c in cleaned_df.columns]
        log.append({"step": "normalize_colnames", "method": "snake_case", "details": "Renamed all columns"})

    after_stats = df_stats(cleaned_df)

    return cleaned_df, log, before_stats, after_stats
