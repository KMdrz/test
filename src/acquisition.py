"""Load and extract the required 2024 FLEMMS worksheets."""

from pathlib import Path
import pandas as pd


TABLE4_COLUMNS = [
    "region",
    "basic_both_number_thousands", "basic_both_rate",
    "basic_male_number_thousands", "basic_male_rate",
    "basic_female_number_thousands", "basic_female_rate",
    "functional_both_number_thousands", "functional_both_rate",
    "functional_male_number_thousands", "functional_male_rate",
    "functional_female_number_thousands", "functional_female_rate",
]

TABLE2_COLUMNS = [
    "region",
    "illiterate_both_number_thousands", "illiterate_both_rate",
    "illiterate_male_number_thousands", "illiterate_male_rate",
    "illiterate_female_number_thousands", "illiterate_female_rate",
    "low_literate_both_number_thousands", "low_literate_both_rate",
    "low_literate_male_number_thousands", "low_literate_male_rate",
    "low_literate_female_number_thousands", "low_literate_female_rate",
    "basic_both_number_thousands", "basic_both_rate",
    "basic_male_number_thousands", "basic_male_rate",
    "basic_female_number_thousands", "basic_female_rate",
]


def _extract_rows(raw: pd.DataFrame, columns: list[str]) -> pd.DataFrame:
    """Extract the national and regional records from the known worksheet layout."""
    # In the supplied workbook, row 8 is the national total and rows 10–27
    # contain the 18 regions. Age-group records begin after the regional section.
    records = []
    for row_index in range(8, min(28, len(raw))):
        region = raw.iat[row_index, 1]
        if pd.isna(region):
            continue

        values = [region] + raw.iloc[row_index, 2:len(columns)+1].tolist()
        if len(values) != len(columns):
            raise ValueError(
                f"Unexpected column count in worksheet row {row_index + 1}: "
                f"expected {len(columns)}, got {len(values)}"
            )
        records.append(values)

    result = pd.DataFrame(records, columns=columns)
    result["region"] = (
        result["region"].astype("string").str.replace(r"\s+", " ", regex=True).str.strip()
    )
    result["is_national"] = result["region"].eq("Philippines")
    return result


def load_flemms_tables(workbook_path: str | Path) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Load Table 2 and Table 4, returning (literacy_levels, basic_functional)."""
    path = Path(workbook_path)
    if not path.exists():
        raise FileNotFoundError(
            f"Workbook not found: {path}. Place the original Excel file in data/raw/."
        )

    try:
        table2_raw = pd.read_excel(path, sheet_name="Table 2", header=None)
        table4_raw = pd.read_excel(path, sheet_name="Table 4", header=None)
    except ValueError as exc:
        raise ValueError("Workbook must contain worksheets named 'Table 2' and 'Table 4'.") from exc

    if table2_raw.shape[1] < 20:
        raise ValueError(f"Table 2 has {table2_raw.shape[1]} columns; expected at least 20.")
    if table4_raw.shape[1] < 14:
        raise ValueError(f"Table 4 has {table4_raw.shape[1]} columns; expected at least 14.")

    literacy_levels = _extract_rows(table2_raw, TABLE2_COLUMNS)
    basic_functional = _extract_rows(table4_raw, TABLE4_COLUMNS)
    return literacy_levels, basic_functional
