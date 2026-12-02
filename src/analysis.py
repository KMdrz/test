
"""Exploratory data analysis functions for the FLEMMS project."""

from pathlib import Path

import numpy as np
import pandas as pd


# Required columns from the integrated dataset.
REQUIRED_COLUMNS = [
    "region",
    "is_national",
    "age5plus_illiterate_both_rate",
    "age5plus_low_literate_both_rate",
    "age5plus_basic_both_rate",
    "age10to64_basic_both_rate",
    "age10to64_functional_both_rate",
    "age10to64_basic_male_rate",
    "age10to64_basic_female_rate",
    "age10to64_functional_male_rate",
    "age10to64_functional_female_rate",
]


def load_analysis_data(file_path):
    """Load and check the integrated dataset."""

    df = pd.read_csv(file_path)

    missing_columns = set(REQUIRED_COLUMNS) - set(df.columns)

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {sorted(missing_columns)}"
        )

    if df.empty:
        raise ValueError("The integrated dataset is empty.")

    return df


def get_regional_data(df):
    """Return regional records without the national total."""

    regional_data = df.loc[
        df["region"].str.casefold() != "philippines"
    ].copy()

    if regional_data.empty:
        raise ValueError("No regional records found.")

    return regional_data


# --------------------------------------------------
# RESEARCH QUESTION 1
# Which regions have the highest and lowest literacy?
# --------------------------------------------------

def get_regional_rankings(df):
    """Rank regions by basic and functional literacy rates."""

    regional_data = get_regional_data(df)

    basic = regional_data[
        ["region", "age10to64_basic_both_rate"]
    ].copy()

    basic = basic.rename(
        columns={
            "age10to64_basic_both_rate": "literacy_rate"
        }
    )

    basic["literacy_type"] = "Basic Literacy"

    functional = regional_data[
        ["region", "age10to64_functional_both_rate"]
    ].copy()

    functional = functional.rename(
        columns={
            "age10to64_functional_both_rate": "literacy_rate"
        }
    )

    functional["literacy_type"] = "Functional Literacy"

    rankings = pd.concat(
        [basic, functional],
        ignore_index=True
    )

    rankings["rank"] = (
        rankings.groupby("literacy_type")["literacy_rate"]
        .rank(method="min", ascending=False)
        .astype(int)
    )

    rankings = rankings.sort_values(
        ["literacy_type", "rank", "region"]
    ).reset_index(drop=True)

    return rankings


# --------------------------------------------------
# RESEARCH QUESTION 2
# Are there differences between male and female rates?
# --------------------------------------------------

def get_gender_comparison(df):
    """Compare male and female basic and functional literacy."""

    regional_data = get_regional_data(df)

    comparison = regional_data[
        [
            "region",
            "age10to64_basic_male_rate",
            "age10to64_basic_female_rate",
            "age10to64_functional_male_rate",
            "age10to64_functional_female_rate",
        ]
    ].copy()

    comparison = comparison.rename(
        columns={
            "age10to64_basic_male_rate": "basic_male_rate",
            "age10to64_basic_female_rate": "basic_female_rate",
            "age10to64_functional_male_rate": "functional_male_rate",
            "age10to64_functional_female_rate": "functional_female_rate",
        }
    )

    # Positive gap means male rate is higher.
    comparison["basic_gender_gap"] = (
        comparison["basic_male_rate"]
        - comparison["basic_female_rate"]
    )

    comparison["functional_gender_gap"] = (
        comparison["functional_male_rate"]
        - comparison["functional_female_rate"]
    )

    return comparison.sort_values("region").reset_index(drop=True)


# --------------------------------------------------
# RESEARCH QUESTION 3
# Do regions with higher basic literacy also have
# higher functional literacy?
# --------------------------------------------------

def analyze_literacy_relationship(df):
    """Calculate the correlation between basic and functional literacy."""

    regional_data = get_regional_data(df)

    relationship = regional_data[
        [
            "region",
            "age10to64_basic_both_rate",
            "age10to64_functional_both_rate",
        ]
    ].copy()

    relationship = relationship.rename(
        columns={
            "age10to64_basic_both_rate": "basic_literacy_rate",
            "age10to64_functional_both_rate": "functional_literacy_rate",
        }
    )

    # Calculate Pearson correlation using NumPy.
    correlation = np.corrcoef(
        relationship["basic_literacy_rate"],
        relationship["functional_literacy_rate"]
    )[0, 1]

    return relationship, correlation


# --------------------------------------------------
# RESEARCH QUESTION 4
# What percentage of the population is illiterate?
# --------------------------------------------------

def get_national_literacy_distribution(df):
    """Extract the national literacy distribution from Table 2."""

    national_data = df.loc[
        df["region"].str.casefold() == "philippines"
    ]

    if len(national_data) != 1:
        raise ValueError(
            "Expected exactly one national record."
        )

    national = national_data.iloc[0]

    distribution = pd.DataFrame({
        "literacy_category": [
            "Illiterate",
            "Low Literate",
            "Basic Literate",
        ],
        "percentage": [
            national["age5plus_illiterate_both_rate"],
            national["age5plus_low_literate_both_rate"],
            national["age5plus_basic_both_rate"],
        ]
    })

    return distribution


# --------------------------------------------------
# RUN ALL ANALYSES
# --------------------------------------------------

def run_all_analyses(file_path):
    """Execute all four research question analyses."""

    df = load_analysis_data(file_path)

    rankings = get_regional_rankings(df)

    gender_comparison = get_gender_comparison(df)

    relationship, correlation = analyze_literacy_relationship(df)

    distribution = get_national_literacy_distribution(df)

    return {
        "rankings": rankings,
        "gender_comparison": gender_comparison,
        "relationship": relationship,
        "correlation": correlation,
        "distribution": distribution,
    }
