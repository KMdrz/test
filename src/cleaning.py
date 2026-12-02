
"""Data cleaning functions for the FLEMMS dataset."""

import pandas as pd


def normalize_region_name(value):
    """Remove unnecessary whitespace from a region name."""
    if pd.isna(value):
        raise ValueError("Region name cannot be missing.")

    normalized = " ".join(str(value).split())

    if not normalized:
        raise ValueError("Region name cannot be blank.")

    return normalized


def make_region_key(value):
    """Create a consistent key for matching region names."""
    return normalize_region_name(value).casefold()


def clean_table(df, table_name):
    """
    Clean a FLEMMS table.

    - Preserve the original DataFrame.
    - Standardize region names.
    - Convert measurement columns to numeric.
    - Recalculate the national-row indicator.
    """
    if not isinstance(df, pd.DataFrame):
        raise TypeError(f"{table_name}: expected a pandas DataFrame.")

    if df.empty:
        raise ValueError(f"{table_name}: cannot clean an empty table.")

    if "region" not in df.columns:
        raise ValueError(f"{table_name}: missing 'region' column.")

    cleaned = df.copy(deep=True)

    # Standardize region names.
    cleaned["region"] = cleaned["region"].apply(
        normalize_region_name
    )

    # Check for duplicate regions after normalization.
    region_keys = cleaned["region"].apply(make_region_key)

    if region_keys.duplicated().any():
        duplicates = cleaned.loc[
            region_keys.duplicated(keep=False), "region"
        ].tolist()

        raise ValueError(
            f"{table_name}: duplicate regions found: {duplicates}"
        )

    # Convert all measurement columns to numeric values.
    excluded_columns = {"region", "is_national"}

    for column in cleaned.columns:
        if column in excluded_columns:
            continue

        original = cleaned[column]

        # Remove commas from numeric text, if present.
        converted = pd.to_numeric(
            original.astype("string").str.replace(
                ",", "", regex=False
            ),
            errors="coerce"
        )

        # Do not silently turn invalid text into missing values.
        invalid_values = original.notna() & converted.isna()

        if invalid_values.any():
            examples = original[invalid_values].head(3).tolist()

            raise ValueError(
                f"{table_name}: invalid numeric values in "
                f"'{column}': {examples}"
            )

        cleaned[column] = converted

    # Identify the national row.
    cleaned["is_national"] = (
        cleaned["region"].str.casefold() == "philippines"
    )

    return cleaned
