
"""Tests for the FLEMMS exploratory data analysis functions."""

import numpy as np
import pandas as pd
import pytest

from src.analysis import (
    load_analysis_data,
    get_regional_data,
    get_regional_rankings,
    get_gender_comparison,
    analyze_literacy_relationship,
    get_national_literacy_distribution,
)


@pytest.fixture
def sample_data():
    """Create a small integrated dataset for testing."""

    return pd.DataFrame({
        "region": ["Philippines", "Region A", "Region B", "Region C"],
        "is_national": [True, False, False, False],

        "age5plus_illiterate_both_rate": [6.0, 5.0, 7.0, 8.0],
        "age5plus_low_literate_both_rate": [4.0, 3.0, 4.0, 5.0],
        "age5plus_basic_both_rate": [90.0, 92.0, 89.0, 87.0],

        "age10to64_basic_both_rate": [95.0, 98.0, 94.0, 90.0],
        "age10to64_functional_both_rate": [75.0, 85.0, 70.0, 60.0],

        "age10to64_basic_male_rate": [94.0, 96.0, 92.0, 88.0],
        "age10to64_basic_female_rate": [96.0, 100.0, 96.0, 92.0],

        "age10to64_functional_male_rate": [73.0, 82.0, 67.0, 57.0],
        "age10to64_functional_female_rate": [77.0, 88.0, 73.0, 63.0],
    })


def test_load_analysis_data_success(tmp_path, sample_data):
    """Test loading a valid integrated CSV file."""

    file_path = tmp_path / "sample.csv"
    sample_data.to_csv(file_path, index=False)

    result = load_analysis_data(file_path)

    assert len(result) == 4
    assert "region" in result.columns


def test_load_analysis_data_missing_columns(tmp_path):
    """Test that missing required columns are rejected."""

    file_path = tmp_path / "invalid.csv"
    pd.DataFrame({"region": ["Region A"]}).to_csv(
        file_path, index=False
    )

    with pytest.raises(ValueError, match="Missing required columns"):
        load_analysis_data(file_path)


def test_load_analysis_data_empty_file(tmp_path, sample_data):
    """Test that an empty dataset is rejected."""

    file_path = tmp_path / "empty.csv"
    sample_data.iloc[0:0].to_csv(file_path, index=False)

    with pytest.raises(ValueError, match="empty"):
        load_analysis_data(file_path)


def test_get_regional_data_excludes_national(sample_data):
    """Test that the Philippines national row is excluded."""

    result = get_regional_data(sample_data)

    assert len(result) == 3
    assert "Philippines" not in result["region"].values


def test_get_regional_data_rejects_no_regions(sample_data):
    """Test that a dataset containing only the national row is rejected."""

    national_only = sample_data.iloc[[0]].copy()

    with pytest.raises(ValueError, match="No regional records"):
        get_regional_data(national_only)


def test_regional_rankings(sample_data):
    """Test regional ranking order and rank values."""

    result = get_regional_rankings(sample_data)

    basic = result[
        result["literacy_type"] == "Basic Literacy"
    ]

    functional = result[
        result["literacy_type"] == "Functional Literacy"
    ]

    assert basic.iloc[0]["region"] == "Region A"
    assert basic.iloc[0]["rank"] == 1

    assert functional.iloc[0]["region"] == "Region A"
    assert functional.iloc[0]["rank"] == 1

    assert len(result) == 6


def test_gender_comparison(sample_data):
    """Test male-female gender gap calculations."""

    result = get_gender_comparison(sample_data)

    region_a = result[
        result["region"] == "Region A"
    ].iloc[0]

    assert region_a["basic_gender_gap"] == -4.0
    assert region_a["functional_gender_gap"] == -6.0


def test_literacy_relationship(sample_data):
    """Test relationship data and Pearson correlation."""

    relationship, correlation = analyze_literacy_relationship(
        sample_data
    )

    assert len(relationship) == 3
    assert correlation > 0
    assert correlation <= 1
    assert correlation >= -1


def test_national_literacy_distribution(sample_data):
    """Test national literacy category percentages."""

    result = get_national_literacy_distribution(sample_data)

    assert result["literacy_category"].tolist() == [
        "Illiterate",
        "Low Literate",
        "Basic Literate",
    ]

    assert result["percentage"].tolist() == [
        6.0,
        4.0,
        90.0,
    ]

    assert result["percentage"].sum() == pytest.approx(100.0)


def test_national_distribution_rejects_missing_national_record(
    sample_data,
):
    """Test that missing national records are rejected."""

    regional_only = sample_data.iloc[1:].copy()

    with pytest.raises(
        ValueError, match="exactly one national record"
    ):
        get_national_literacy_distribution(regional_only)


def test_national_distribution_rejects_duplicate_national_records(
    sample_data,
):
    """Test that duplicate national records are rejected."""

    duplicated = pd.concat(
        [sample_data, sample_data.iloc[[0]]],
        ignore_index=True,
    )

    with pytest.raises(
        ValueError, match="exactly one national record"
    ):
        get_national_literacy_distribution(duplicated)
