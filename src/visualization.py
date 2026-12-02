
"""Visualization functions for the Philippine FLEMMS analysis."""

from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt


def create_visualizations(processed_dir, output_dir):
    """Generate four figures using the processed EDA datasets."""

    processed_dir = Path(processed_dir)
    output_dir = Path(output_dir)

    output_dir.mkdir(parents=True, exist_ok=True)

    # Load the four EDA output files.
    rankings = pd.read_csv(
        processed_dir / "regional_rankings.csv"
    )

    gender = pd.read_csv(
        processed_dir / "gender_comparison.csv"
    )

    relationship = pd.read_csv(
        processed_dir / "literacy_relationship.csv"
    )

    distribution = pd.read_csv(
        processed_dir / "national_literacy_distribution.csv"
    )

    # Check that the expected data is available.
    required_ranking = {
        "region", "literacy_rate", "literacy_type"
    }

    required_gender = {
        "region",
        "basic_male_rate",
        "basic_female_rate",
        "functional_male_rate",
        "functional_female_rate",
    }

    required_relationship = {
        "region",
        "basic_literacy_rate",
        "functional_literacy_rate",
    }

    required_distribution = {
        "literacy_category", "percentage"
    }

    if not required_ranking.issubset(rankings.columns):
        raise ValueError("Regional rankings file has missing columns.")

    if not required_gender.issubset(gender.columns):
        raise ValueError("Gender comparison file has missing columns.")

    if not required_relationship.issubset(relationship.columns):
        raise ValueError("Literacy relationship file has missing columns.")

    if not required_distribution.issubset(distribution.columns):
        raise ValueError("National distribution file has missing columns.")

    # --------------------------------------------------
    # FIGURE 1: REGIONAL LITERACY RANKINGS
    # --------------------------------------------------

    basic = rankings[
        rankings["literacy_type"] == "Basic Literacy"
    ].sort_values("literacy_rate")

    functional = rankings[
        rankings["literacy_type"] == "Functional Literacy"
    ].sort_values("literacy_rate")

    fig, axes = plt.subplots(
        nrows=1,
        ncols=2,
        figsize=(16, 10)
    )

    axes[0].barh(
        basic["region"],
        basic["literacy_rate"]
    )

    axes[0].set_title("Basic Literacy Rates by Region")
    axes[0].set_xlabel("Literacy Rate (%)")
    axes[0].set_ylabel("Region")
    axes[0].set_xlim(0, 105)

    axes[1].barh(
        functional["region"],
        functional["literacy_rate"]
    )

    axes[1].set_title("Functional Literacy Rates by Region")
    axes[1].set_xlabel("Literacy Rate (%)")
    axes[1].set_ylabel("")
    axes[1].set_xlim(0, 105)

    fig.suptitle(
        "Regional Basic and Functional Literacy Rates",
        fontsize=16
    )

    fig.tight_layout()

    fig.savefig(
        output_dir / "figure1_regional_literacy.png",
        dpi=300,
        bbox_inches="tight"
    )

    plt.close(fig)

    # --------------------------------------------------
    # FIGURE 2: MALE AND FEMALE LITERACY COMPARISON
    # --------------------------------------------------

    gender = gender.sort_values("region")

    regions = gender["region"]
    y_positions = np.arange(len(regions))
    bar_height = 0.35

    fig, axes = plt.subplots(
        nrows=1,
        ncols=2,
        figsize=(17, 12)
    )

    axes[0].barh(
        y_positions - bar_height / 2,
        gender["basic_male_rate"],
        height=bar_height,
        label="Male"
    )

    axes[0].barh(
        y_positions + bar_height / 2,
        gender["basic_female_rate"],
        height=bar_height,
        label="Female"
    )

    axes[0].set_yticks(y_positions)
    axes[0].set_yticklabels(regions)
    axes[0].set_title("Basic Literacy")
    axes[0].set_xlabel("Literacy Rate (%)")
    axes[0].set_xlim(0, 105)
    axes[0].legend()

    axes[1].barh(
        y_positions - bar_height / 2,
        gender["functional_male_rate"],
        height=bar_height,
        label="Male"
    )

    axes[1].barh(
        y_positions + bar_height / 2,
        gender["functional_female_rate"],
        height=bar_height,
        label="Female"
    )

    axes[1].set_yticks(y_positions)
    axes[1].set_yticklabels(regions)
    axes[1].set_title("Functional Literacy")
    axes[1].set_xlabel("Literacy Rate (%)")
    axes[1].set_xlim(0, 105)
    axes[1].legend()

    fig.suptitle(
        "Male and Female Literacy Rates Across Regions",
        fontsize=16
    )

    fig.tight_layout()

    fig.savefig(
        output_dir / "figure2_gender_comparison.png",
        dpi=300,
        bbox_inches="tight"
    )

    plt.close(fig)

    # --------------------------------------------------
    # FIGURE 3: BASIC VS. FUNCTIONAL LITERACY
    # --------------------------------------------------

    x = relationship["basic_literacy_rate"]
    y = relationship["functional_literacy_rate"]

    correlation = np.corrcoef(x, y)[0, 1]

    # Calculate the least-squares trend line.
    slope, intercept = np.polyfit(x, y, 1)

    trend_x = np.linspace(x.min(), x.max(), 100)
    trend_y = slope * trend_x + intercept

    fig, ax = plt.subplots(figsize=(10, 7))

    ax.scatter(
        x,
        y,
        s=65,
        label="Regions"
    )

    ax.plot(
        trend_x,
        trend_y,
        linestyle="--",
        label="Trend line"
    )

    ax.set_title(
        "Relationship Between Basic and Functional Literacy"
    )

    ax.set_xlabel("Basic Literacy Rate (%)")
    ax.set_ylabel("Functional Literacy Rate (%)")

    ax.text(
        0.05,
        0.95,
        f"Pearson correlation = {correlation:.4f}",
        transform=ax.transAxes,
        verticalalignment="top"
    )


    ax.grid(alpha=0.3)

    fig.tight_layout()

    fig.savefig(
        output_dir / "figure3_literacy_relationship.png",
        dpi=300,
        bbox_inches="tight"
    )

    plt.close(fig)

    # --------------------------------------------------
    # FIGURE 4: NATIONAL LITERACY DISTRIBUTION
    # --------------------------------------------------

    fig, ax = plt.subplots(figsize=(9, 7))

    ax.pie(
        distribution["percentage"],
        labels=distribution["literacy_category"],
        autopct="%1.2f%%",
        startangle=90,
        counterclock=False
    )

    ax.set_title(
        "National Literacy Distribution (Table 2 Population)"
    )

    ax.axis("equal")

    fig.tight_layout()

    fig.savefig(
        output_dir / "figure4_national_literacy_distribution.png",
        dpi=300,
        bbox_inches="tight"
    )

    plt.close(fig)

    print("\nVisualization generation completed!")
    print(f"Figures saved in: {output_dir}")
