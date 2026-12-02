
import pandas as pd
import pytest

from src.cleaning import (
    normalize_region_name,
    make_region_key,
    clean_table
)


def test_normalize_region_name():
    assert normalize_region_name(
        "  Central   Luzon  "
    ) == "Central Luzon"


def test_make_region_key():
    assert make_region_key(
        "Central Luzon"
    ) == "central luzon"


def test_clean_table_converts_numeric_values():
    df = pd.DataFrame({
        "region": ["Central Luzon"],
        "basic_both_rate": ["95.5"],
        "population": ["1,250"]
    })

    result = clean_table(df, "Test Table")

    assert result.loc[0, "basic_both_rate"] == 95.5
    assert result.loc[0, "population"] == 1250
    assert pd.api.types.is_numeric_dtype(
        result["basic_both_rate"]
    )


def test_clean_table_identifies_national_record():
    df = pd.DataFrame({
        "region": ["Philippines"],
        "basic_both_rate": [95.5]
    })

    result = clean_table(df, "Test Table")

    assert result.loc[0, "is_national"]


def test_clean_table_rejects_duplicate_regions():
    df = pd.DataFrame({
        "region": ["Central Luzon", " central   luzon "],
        "basic_both_rate": [95.5, 96.0]
    })

    with pytest.raises(ValueError):
        clean_table(df, "Test Table")


def test_clean_table_rejects_invalid_numeric_values():
    df = pd.DataFrame({
        "region": ["Central Luzon"],
        "basic_both_rate": ["not a number"]
    })

    with pytest.raises(ValueError):
        clean_table(df, "Test Table")


def test_clean_table_does_not_modify_original():
    df = pd.DataFrame({
        "region": ["  Central Luzon  "],
        "basic_both_rate": ["95.5"]
    })

    original = df.copy(deep=True)

    clean_table(df, "Test Table")

    pd.testing.assert_frame_equal(df, original)
