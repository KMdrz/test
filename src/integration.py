
"""Integration functions for the FLEMMS dataset."""

from src.cleaning import make_region_key


TABLE2_PREFIX = "age5plus_"
TABLE4_PREFIX = "age10to64_"


def integrate_tables(literacy_levels, basic_functional):
    """
    Integrate Table 2 and Table 4 using region names.

    Table 2 covers the literacy distribution.
    Table 4 contains basic and functional literacy measures.

    Prefixes preserve the distinction between the tables'
    age populations.
    """

    left = literacy_levels.copy(deep=True)
    right = basic_functional.copy(deep=True)

    # Check that both tables have a region column.
    for table_name, frame in [
        ("Table 2", left),
        ("Table 4", right)
    ]:
        if "region" not in frame.columns:
            raise ValueError(
                f"{table_name}: missing 'region' column."
            )

        frame["region_key"] = frame["region"].apply(
            make_region_key
        )

        if frame["region_key"].duplicated().any():
            raise ValueError(
                f"{table_name}: region keys must be unique."
            )

    # Remove existing indicators before integration.
    left = left.drop(
        columns=["is_national"],
        errors="ignore"
    )

    right = right.drop(
        columns=["is_national", "region"],
        errors="ignore"
    )

    # Prefix Table 2 measurement columns.
    left = left.rename(
        columns={
            column: f"{TABLE2_PREFIX}{column}"
            for column in left.columns
            if column not in {"region", "region_key"}
        }
    )

    # Prefix Table 4 measurement columns.
    right = right.rename(
        columns={
            column: f"{TABLE4_PREFIX}{column}"
            for column in right.columns
            if column != "region_key"
        }
    )

    # Merge using the standardized region key.
    merged = left.merge(
        right,
        on="region_key",
        how="outer",
        validate="one_to_one",
        indicator=True
    )

    # Every region should exist in both tables.
    unmatched = merged.loc[
        merged["_merge"] != "both",
        ["region", "_merge"]
    ]

    if not unmatched.empty:
        raise ValueError(
            "Unmatched regions found during integration: "
            f"{unmatched.to_dict(orient='records')}"
        )

    # Check that no records were unexpectedly added or lost.
    if len(merged) != len(left) or len(merged) != len(right):
        raise ValueError(
            "Integration row-count check failed."
        )

    merged = merged.drop(columns=["_merge"])

    # Recalculate the national indicator.
    merged["is_national"] = (
        merged["region"].str.casefold() == "philippines"
    )

    if merged["region"].duplicated().any():
        raise ValueError(
            "Integrated dataset contains duplicate regions."
        )

    # Put the national record first, followed by regions.
    merged = merged.sort_values(
        ["is_national", "region"],
        ascending=[False, True]
    ).reset_index(drop=True)

    return merged
