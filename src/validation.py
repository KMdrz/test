"""Initial quality checks for extracted FLEMMS data."""

import pandas as pd


def validate_table(
    df: pd.DataFrame,
    required_columns: list[str],
    rate_columns: list[str],
    table_name: str,
) -> None:
    """Raise ValueError when required fields or percentage values are invalid."""
    missing_columns = sorted(set(required_columns) - set(df.columns))
    if missing_columns:
        raise ValueError(f"{table_name}: missing required columns: {missing_columns}")

    if df.empty:
        raise ValueError(f"{table_name}: extracted dataset is empty.")

    if df["region"].isna().any() or df["region"].str.strip().eq("").any():
        raise ValueError(f"{table_name}: missing or blank region names.")

    duplicated = df.loc[~df["is_national"], "region"].duplicated()
    if duplicated.any():
        duplicate_names = df.loc[~df["is_national"], "region"][duplicated].tolist()
        raise ValueError(f"{table_name}: duplicate regional records: {duplicate_names}")

    for column in rate_columns:
        values = pd.to_numeric(df[column], errors="coerce")
        if values.isna().any():
            raise ValueError(f"{table_name}: {column} contains missing or non-numeric values.")
        if not values.between(0, 100).all():
            raise ValueError(f"{table_name}: {column} contains values outside 0–100.")

    numeric_columns = [c for c in required_columns if c != "region"]
    for column in numeric_columns:
        values = pd.to_numeric(df[column], errors="coerce")
        if values.isna().any():
            raise ValueError(f"{table_name}: {column} contains missing or non-numeric values.")
