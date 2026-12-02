"""Main execution file for the FLEMMS analysis project."""

import logging
from pathlib import Path

from src.acquisition import (
    load_flemms_tables,
    TABLE2_COLUMNS,
    TABLE4_COLUMNS
)
from src.validation import validate_table
from src.cleaning import clean_table
from src.integration import integrate_tables
from src.analysis import run_all_analyses
from src.visualization import create_visualizations


# Project directories.
BASE_DIR = Path(__file__).resolve().parent

WORKBOOK_PATH = (
    BASE_DIR / "data" / "raw" /
    "2024 FLEMMS Statistical Tables.xlsx"
)

OUTPUT_DIR = BASE_DIR / "data" / "processed"
LOG_DIR = BASE_DIR / "logs"


def setup_logging():
    """Configure workflow logging."""

    LOG_DIR.mkdir(parents=True, exist_ok=True)

    logging.basicConfig(
        filename=LOG_DIR / "workflow.log",
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s",
        force=True
    )


def main():
    """Execute the complete data workflow."""

    setup_logging()
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    logging.info("Starting FLEMMS data workflow.")

    # 1. Data acquisition.
    logging.info("Loading original Excel workbook.")

    table2, table4 = load_flemms_tables(WORKBOOK_PATH)

    # 2. Prepare validation column lists.
    table2_rate_columns = [
        column for column in TABLE2_COLUMNS
        if column.endswith("_rate")
    ]

    table4_rate_columns = [
        column for column in TABLE4_COLUMNS
        if column.endswith("_rate")
    ]

    # 3. Initial validation.
    logging.info("Validating acquired tables.")

    validate_table(
        table2,
        TABLE2_COLUMNS,
        table2_rate_columns,
        "Table 2"
    )

    validate_table(
        table4,
        TABLE4_COLUMNS,
        table4_rate_columns,
        "Table 4"
    )

    # 4. Data cleaning.
    logging.info("Cleaning Table 2.")

    clean_table2 = clean_table(
        table2,
        "Table 2"
    )

    logging.info("Cleaning Table 4.")

    clean_table4 = clean_table(
        table4,
        "Table 4"
    )

    # 5. Validate cleaned tables.
    logging.info("Validating cleaned tables.")

    validate_table(
        clean_table2,
        TABLE2_COLUMNS,
        table2_rate_columns,
        "Cleaned Table 2"
    )

    validate_table(
        clean_table4,
        TABLE4_COLUMNS,
        table4_rate_columns,
        "Cleaned Table 4"
    )

    # 6. Data integration.
    logging.info("Integrating cleaned tables.")

    integrated_data = integrate_tables(
        clean_table2,
        clean_table4
    )

    # 7. Export processed datasets.
    clean_table2.to_csv(
        OUTPUT_DIR / "table2_literacy_levels_clean.csv",
        index=False
    )

    clean_table4.to_csv(
        OUTPUT_DIR / "table4_basic_functional_clean.csv",
        index=False
    )

    integrated_data.to_csv(
        OUTPUT_DIR / "integrated_literacy_data.csv",
        index=False
    )

    logging.info("All datasets successfully exported.")
    logging.info("Workflow completed successfully.")

    print("\nFLEMMS workflow completed successfully!")
    print(f"Table 2 records: {len(clean_table2)}")
    print(f"Table 4 records: {len(clean_table4)}")
    print(f"Integrated records: {len(integrated_data)}")
    print(f"Output directory: {OUTPUT_DIR}")

    # 8. Exploratory Data Analysis.
    logging.info("Starting exploratory data analysis.")

    analysis_results = run_all_analyses(
        OUTPUT_DIR / "integrated_literacy_data.csv"
    )

    # Export regional rankings.
    analysis_results["rankings"].to_csv(
        OUTPUT_DIR / "regional_rankings.csv",
        index=False
    )

    # Export gender comparison.
    analysis_results["gender_comparison"].to_csv(
        OUTPUT_DIR / "gender_comparison.csv",
        index=False
    )

    # Export basic and functional literacy relationship.
    analysis_results["relationship"].to_csv(
        OUTPUT_DIR / "literacy_relationship.csv",
        index=False
    )

    # Export national literacy distribution.
    analysis_results["distribution"].to_csv(
        OUTPUT_DIR / "national_literacy_distribution.csv",
        index=False
    )

    # Display correlation result.
    print("\nBASIC AND FUNCTIONAL LITERACY CORRELATION")
    print(
        f"Pearson correlation: "
        f"{analysis_results['correlation']:.4f}"
    )

    # Display national literacy distribution.
    print("\nNATIONAL LITERACY DISTRIBUTION")
    print(analysis_results["distribution"].to_string(index=False))

    logging.info("Exploratory data analysis completed.")

        # 9. Generate data visualizations.
    logging.info("Generating data visualizations.")

    VISUALIZATION_DIR = BASE_DIR / "visualizations"

    create_visualizations(
        OUTPUT_DIR,
        VISUALIZATION_DIR
    )

    logging.info("Data visualizations completed.")


if __name__ == "__main__":
    main()
