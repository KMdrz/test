
"""Tests for FLEMMS Excel data acquisition."""

import pandas as pd
import pytest

from src.acquisition import (
    TABLE2_COLUMNS,
    TABLE4_COLUMNS,
    _extract_rows,
    load_flemms_tables,
)


@pytest.fixture
def sample_workbook(tmp_path):
    """Create a temporary Excel workbook with both required worksheets."""

    table2 = pd.DataFrame(
        None,
        index=range(28),
        columns=range(20),
    )

    table4 = pd.DataFrame(
        None,
        index=range(28),
        columns=range(14),
    )

    # National record.
    table2.iat[8, 1] = "Philippines"
    table4.iat[8, 1] = "Philippines"

    for column in range(2, 20):
        table2.iat[8, column] = column

    for column in range(2, 14):
        table4.iat[8, column] = column

    # Regional records.
    for index in range(18):
        row = 10 + index
        region_name = f"Region {index + 1}"

        table2.iat[row, 1] = region_name
        table4.iat[row, 1] = region_name

        for column in range(2, 20):
            table2.iat[row, column] = column + index

        for column in range(2, 14):
            table4.iat[row, column] = column + index

    workbook_path = tmp_path / "sample_flemms.xlsx"

    with pd.ExcelWriter(workbook_path, engine="openpyxl") as writer:
        table2.to_excel(
            writer,
            sheet_name="Table 2",
            index=False,
            header=False,
        )

        table4.to_excel(
            writer,
            sheet_name="Table 4",
            index=False,
            header=False,
        )

    return workbook_path


def test_load_flemms_tables_success(sample_workbook):
    """Test that both worksheets are loaded successfully."""

    literacy_levels, basic_functional = load_flemms_tables(
        sample_workbook
    )

    assert len(literacy_levels) == 19
    assert len(basic_functional) == 19

    assert "region" in literacy_levels.columns
    assert "region" in basic_functional.columns

    assert literacy_levels.iloc[0]["region"] == "Philippines"
    assert basic_functional.iloc[0]["region"] == "Philippines"


def test_table2_has_expected_columns(sample_workbook):
    """Test that Table 2 receives the correct column names."""

    literacy_levels, _ = load_flemms_tables(sample_workbook)

    expected_columns = TABLE2_COLUMNS + ["is_national"]

    assert literacy_levels.columns.tolist() == expected_columns


def test_table4_has_expected_columns(sample_workbook):
    """Test that Table 4 receives the correct column names."""

    _, basic_functional = load_flemms_tables(sample_workbook)

    expected_columns = TABLE4_COLUMNS + ["is_national"]

    assert basic_functional.columns.tolist() == expected_columns


def test_extracted_values_are_preserved(sample_workbook):
    """Test that extracted measurement values match the workbook."""

    literacy_levels, basic_functional = load_flemms_tables(
        sample_workbook
    )

    assert literacy_levels.iloc[0]["illiterate_both_number_thousands"] == 2
    assert basic_functional.iloc[0]["basic_both_number_thousands"] == 2

    assert literacy_levels.iloc[1]["region"] == "Region 1"
    assert basic_functional.iloc[1]["region"] == "Region 1"


def test_national_flag_is_correct(sample_workbook):
    """Test that only the Philippines row is marked as national."""

    literacy_levels, basic_functional = load_flemms_tables(
        sample_workbook
    )

    assert literacy_levels.iloc[0]["is_national"]
    assert basic_functional.iloc[0]["is_national"]

    assert not literacy_levels.iloc[1:]["is_national"].any()
    assert not basic_functional.iloc[1:]["is_national"].any()


def test_missing_workbook_raises_error(tmp_path):
    """Test that a nonexistent workbook raises FileNotFoundError."""

    missing_path = tmp_path / "missing.xlsx"

    with pytest.raises(FileNotFoundError, match="Workbook not found"):
        load_flemms_tables(missing_path)


def test_missing_worksheet_raises_error(tmp_path):
    """Test that missing required worksheets are rejected."""

    workbook_path = tmp_path / "incomplete.xlsx"

    with pd.ExcelWriter(workbook_path, engine="openpyxl") as writer:
        pd.DataFrame([[1, 2, 3]]).to_excel(
            writer,
            sheet_name="Table 2",
            index=False,
            header=False,
        )

    with pytest.raises(ValueError, match="must contain worksheets"):
        load_flemms_tables(workbook_path)


def test_table2_insufficient_columns_raises_error(tmp_path):
    """Test that Table 2 with too few columns is rejected."""

    workbook_path = tmp_path / "short_table2.xlsx"

    with pd.ExcelWriter(workbook_path, engine="openpyxl") as writer:
        pd.DataFrame(
            [[None] * 19 for _ in range(28)]
        ).to_excel(
            writer,
            sheet_name="Table 2",
            index=False,
            header=False,
        )

        pd.DataFrame(
            [[None] * 14 for _ in range(28)]
        ).to_excel(
            writer,
            sheet_name="Table 4",
            index=False,
            header=False,
        )

    with pytest.raises(ValueError, match="Table 2 has"):
        load_flemms_tables(workbook_path)



def test_table4_insufficient_columns_raises_error(tmp_path):
    """Test that Table 4 with too few columns is rejected."""

    workbook_path = tmp_path / "short_table4.xlsx"

    table2 = pd.DataFrame(
        [[None] * 20 for _ in range(28)]
    )

    table4 = pd.DataFrame(
        [[None] * 13 for _ in range(28)]
    )

    # Add values so Excel preserves the worksheet dimensions.
    table2.iat[0, 19] = "Table 2 marker"
    table4.iat[0, 12] = "Table 4 marker"

    with pd.ExcelWriter(workbook_path, engine="openpyxl") as writer:
        table2.to_excel(
            writer,
            sheet_name="Table 2",
            index=False,
            header=False,
        )

        table4.to_excel(
            writer,
            sheet_name="Table 4",
            index=False,
            header=False,
        )

    with pytest.raises(ValueError, match="Table 4 has"):
        load_flemms_tables(workbook_path)




def test_extract_rows_rejects_incomplete_layout():
    """Test that rows with insufficient measurement columns are rejected."""

    raw = pd.DataFrame(
        [[None, None, None] for _ in range(9)]
    )

    # Row index 8 is where extraction begins.
    raw.iat[8, 1] = "Region A"
    raw.iat[8, 2] = 10

    with pytest.raises(ValueError, match="Unexpected column count"):
        _extract_rows(
            raw,
            ["region", "value1", "value2", "value3"]
        )

