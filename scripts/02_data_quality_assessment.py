
# ==================================================
# PROJECT: Dime Logistics - Group 5
# STAGE: Detailed Data Quality Assessment
# ==================================================

import pandas as pd
from pathlib import Path

# 1. Define project paths
PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DATA = PROJECT_ROOT / "data" / "raw"
REPORTS = PROJECT_ROOT / "reports"

REPORTS.mkdir(parents=True, exist_ok=True)

# 2. Create a list for quality results
quality_results = []

# 3. Load and examine each dataset
for file in sorted(RAW_DATA.glob("*.csv")):

    df = pd.read_csv(file)

    print(f"\nAnalysing: {file.name}")
    print("=" * 70)

    # 4. Examine each column
    for column in df.columns:

        missing_count = df[column].isna().sum()

        missing_percentage = (
            missing_count / len(df) * 100
            if len(df) > 0 else 0
        )

        blank_count = (
            df[column]
            .astype("string")
            .str.strip()
            .eq("")
            .sum()
        )

        quality_results.append({
            "Dataset": file.stem,
            "Column": column,
            "Data_Type": str(df[column].dtype),
            "Total_Rows": len(df),
            "Missing_Values": missing_count,
            "Missing_Percentage": round(
                missing_percentage, 2
            ),
            "Blank_Values": blank_count,
            "Unique_Values": df[column].nunique()
        })

# 5. Create the column-level quality report
quality_df = pd.DataFrame(quality_results)

# 6. Identify columns containing missing values
missing_df = quality_df[
    quality_df["Missing_Values"] > 0
].sort_values(
    "Missing_Values", ascending=False
)

# 7. Display missing value results
print("\nCOLUMNS CONTAINING MISSING VALUES")
print("=" * 70)
print(missing_df.to_string(index=False))

# 8. Save the reports
quality_df.to_csv(
    REPORTS / "column_quality_report.csv",
    index=False
)

missing_df.to_csv(
    REPORTS / "missing_values_report.csv",
    index=False
)

print("\nData quality assessment completed.")
print("Reports saved successfully.")
