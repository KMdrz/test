import pandas as pd
import pytest
from src.validation import validate_table


def sample_data():
    return pd.DataFrame({
        "region": ["Philippines", "Region A"],
        "is_national": [True, False],
        "rate": [90.0, 85.0],
        "population": [1000.0, 100.0],
    })


def test_valid_data_passes():
    df = sample_data()
    validate_table(df, ["region", "rate", "population"], ["rate"], "sample")


def test_rate_above_100_fails():
    df = sample_data()
    df.loc[1, "rate"] = 101
    with pytest.raises(ValueError, match="outside 0–100"):
        validate_table(df, ["region", "rate", "population"], ["rate"], "sample")


def test_missing_numeric_value_fails():
    df = sample_data()
    df.loc[1, "population"] = None
    with pytest.raises(ValueError, match="missing or non-numeric"):
        validate_table(df, ["region", "rate", "population"], ["rate"], "sample")


def test_duplicate_region_fails():
    df = sample_data()
    df.loc[0, "region"] = "Region A"
    df.loc[0, "is_national"] = False
    with pytest.raises(ValueError, match="duplicate regional"):
        validate_table(df, ["region", "rate", "population"], ["rate"], "sample")
