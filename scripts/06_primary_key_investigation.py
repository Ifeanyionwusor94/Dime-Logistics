
# ==================================================
# PROJECT: Dime Logistics - Group 5
# ROLE: Data Scientist
# STAGE: Primary Key Investigation
# ==================================================

import pandas as pd
from pathlib import Path

# 1. Define project paths
PROJECT_ROOT = Path(__file__).resolve().parents[1]

RAW_DATA = PROJECT_ROOT / "data" / "raw"
REPORTS = PROJECT_ROOT / "reports"

REPORTS.mkdir(parents=True, exist_ok=True)

# 2. Load the data dictionary
dictionary_file = (
    RAW_DATA / "Dime_Data_Dictionary.xlsx"
)

data_dictionary = pd.read_excel(
    dictionary_file,
    sheet_name=None
)

# 3. Inspect the data dictionary
print("\nDATA DICTIONARY INVESTIGATION")
print("=" * 60)

for sheet_name, sheet in data_dictionary.items():

    print(f"\nSheet: {sheet_name}")
    print("Rows:", len(sheet))
    print("Columns:", sheet.columns.tolist())

    print(sheet.head(10).to_string(index=False))

# 4. Create a list for key investigation
key_results = []

# 5. Investigate all CSV datasets
for file in sorted(RAW_DATA.glob("*.csv")):

    # Preserve identifier formatting
    df = pd.read_csv(file, dtype="string")

    print(f"\nDATASET: {file.stem}")
    print("=" * 60)

    print("Available columns:")
    print(df.columns.tolist())

    # Identify possible identifier columns
    candidate_columns = [
        column for column in df.columns
        if column.strip().lower().endswith("_id")
        or column.strip().lower() == "id"
    ]

    print("Candidate ID columns:", candidate_columns)

    # 6. Investigate each candidate identifier
    for column in candidate_columns:

        values = df[column]

        # Treat whitespace-only values as missing
        blank_mask = (
            values.isna()
            | values.str.strip().eq("").fillna(False)
        )

        non_missing = values[~blank_mask]

        total_rows = len(df)

        missing_count = int(blank_mask.sum())

        unique_count = non_missing.nunique()

        duplicate_count = int(
            non_missing.duplicated().sum()
        )

        # Test uniqueness without approving a key
        if total_rows == 0:
            assessment = "Empty dataset"

        elif missing_count == 0 and duplicate_count == 0:
            assessment = "Unique and complete - review as key"

        else:
            assessment = "Not unique or incomplete"

        # 7. Store results
        key_results.append({
            "Dataset": file.stem,
            "Candidate_Column": column,
            "Total_Rows": total_rows,
            "Missing_IDs": missing_count,
            "Distinct_IDs": unique_count,
            "Duplicate_IDs": duplicate_count,
            "Assessment": assessment
        })

# 8. Create investigation report
key_report = pd.DataFrame(key_results)

# 9. Display results
print("\nPRIMARY KEY CANDIDATE INVESTIGATION")
print("=" * 75)

print(key_report.to_string(index=False))

# 10. Save report
output_file = (
    REPORTS / "primary_key_investigation.csv"
)

key_report.to_csv(
    output_file,
    index=False
)

print("\nPrimary key investigation completed.")
print("Report saved:", output_file)
print("No primary keys have been formally assigned.")
print("No original records have been modified.")
