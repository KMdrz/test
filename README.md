# Philippine Literacy Analysis – 2024 FLEMMS

A reproducible Python project analyzing regional and gender-based literacy patterns using the Philippine Statistics Authority's 2024 FLEMMS statistical tables.

## Setup

1. Create and activate a virtual environment.
2. Install dependencies: `pip install -r requirements.txt`
3. Place the original workbook at:  
   `data/raw/2024 FLEMMS Statistical Tables.xlsx`
4. Run the full data processing pipeline:  
   `python main.py`
5. Run tests:  
   `pytest -v`

## Data Processing Workflow

The project follows a modular data processing workflow:

- **Acquisition** – Reads the required worksheets from the original Excel workbook and extracts national and regional records.
- **Validation** – Checks required columns, missing fields, and invalid percentage values.
- **Cleaning** – Standardizes and prepares the extracted data for analysis.
- **Integration** – Combines Table 2 and Table 4 using region as the common key while preserving their separate age-group measurements.
- **Analysis** – Produces regional rankings, gender comparisons, literacy relationships, and national literacy distributions.
- **Visualization** – Generates charts to communicate the results.

## Generated Outputs

### Processed Data

The pipeline generates the following CSV files in `data/processed/`:

- `table2_literacy_levels_clean.csv`
- `table4_basic_functional_clean.csv`
- `integrated_literacy_data.csv`
- `regional_rankings.csv`
- `gender_comparison.csv`
- `literacy_relationship.csv`
- `national_literacy_distribution.csv`

### Visualizations

The pipeline generates four figures in `visualizations/`:

- `figure1_regional_literacy.png` – Regional basic and functional literacy rates.
- `figure2_gender_comparison.png` – Male and female literacy rate comparisons.
- `figure3_literacy_relationship.png` – Relationship between basic and functional literacy rates across regions.
- `figure4_national_literacy_distribution.png` – National distribution of literacy levels.