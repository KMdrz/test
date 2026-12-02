
"""Tests for the FLEMMS data visualization module."""

import pandas as pd
import pytest

from PIL import Image

from src.visualization import create_visualizations


@pytest.fixture
def sample_visualization_data(tmp_path):
    """Create sample CSV files required by the visualization module."""

    processed_dir = tmp_path / "processed"
    processed_dir.mkdir()

    rankings = pd.DataFrame({
        "region": ["Region A", "Region B", "Region C"] * 2,
        "literacy_rate": [98.0, 94.0, 90.0, 85.0, 75.0, 65.0],
        "literacy_type": [
            "Basic Literacy",
            "Basic Literacy",
            "Basic Literacy",
            "Functional Literacy",
            "Functional Literacy",
            "Functional Literacy",
        ],
        "rank": [1, 2, 3, 1, 2, 3],
    })

    gender = pd.DataFrame({
        "region": ["Region A", "Region B", "Region C"],
        "basic_male_rate": [96.0, 92.0, 88.0],
        "basic_female_rate": [98.0, 96.0, 92.0],
        "functional_male_rate": [82.0, 72.0, 62.0],
        "functional_female_rate": [88.0, 78.0, 68.0],
    })

    relationship = pd.DataFrame({
        "region": ["Region A", "Region B", "Region C"],
        "basic_literacy_rate": [98.0, 94.0, 90.0],
        "functional_literacy_rate": [85.0, 75.0, 65.0],
    })

    distribution = pd.DataFrame({
        "literacy_category": [
            "Illiterate",
            "Low Literate",
            "Basic Literate",
        ],
        "percentage": [6.0, 4.0, 90.0],
    })

    rankings.to_csv(
        processed_dir / "regional_rankings.csv",
        index=False,
    )

    gender.to_csv(
        processed_dir / "gender_comparison.csv",
        index=False,
    )

    relationship.to_csv(
        processed_dir / "literacy_relationship.csv",
        index=False,
    )

    distribution.to_csv(
        processed_dir / "national_literacy_distribution.csv",
        index=False,
    )

    return processed_dir


def test_visualizations_generate_successfully(
    tmp_path,
    sample_visualization_data,
):
    """Test that all four visualization files are generated."""

    output_dir = tmp_path / "visualizations"

    create_visualizations(
        sample_visualization_data,
        output_dir,
    )

    expected_files = [
        "figure1_regional_literacy.png",
        "figure2_gender_comparison.png",
        "figure3_literacy_relationship.png",
        "figure4_national_literacy_distribution.png",
    ]

    for filename in expected_files:
        file_path = output_dir / filename

        assert file_path.exists()
        assert file_path.stat().st_size > 0


def test_generated_visualizations_are_valid_png(
    tmp_path,
    sample_visualization_data,
):
    """Test that generated files are valid PNG images."""

    output_dir = tmp_path / "visualizations"

    create_visualizations(
        sample_visualization_data,
        output_dir,
    )

    expected_files = [
        "figure1_regional_literacy.png",
        "figure2_gender_comparison.png",
        "figure3_literacy_relationship.png",
        "figure4_national_literacy_distribution.png",
    ]

    for filename in expected_files:
        with Image.open(output_dir / filename) as image:
            assert image.format == "PNG"
            assert image.width > 0
            assert image.height > 0


def test_visualization_rejects_missing_columns(
    tmp_path,
    sample_visualization_data,
):
    """Test that missing required columns are rejected."""

    rankings_path = (
        sample_visualization_data / "regional_rankings.csv"
    )

    invalid_rankings = pd.DataFrame({
        "region": ["Region A"],
        "literacy_rate": [95.0],
    })

    invalid_rankings.to_csv(
        rankings_path,
        index=False,
    )

    output_dir = tmp_path / "visualizations"

    with pytest.raises(
        ValueError,
        match="Regional rankings file has missing columns",
    ):
        create_visualizations(
            sample_visualization_data,
            output_dir,
        )


def test_visualization_rejects_missing_input_file(
    tmp_path,
):
    """Test that missing CSV input files raise FileNotFoundError."""

    processed_dir = tmp_path / "processed"
    processed_dir.mkdir()

    output_dir = tmp_path / "visualizations"

    with pytest.raises(FileNotFoundError):
        create_visualizations(
            processed_dir,
            output_dir,
        )
