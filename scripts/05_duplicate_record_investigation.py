
# ==================================================
# PROJECT: Dime Logistics - Group 5
# ROLE: Data Scientist
# STAGE: Duplicate Record Investigation
# ==================================================

import pandas as pd
from pathlib import Path

# 1. Define project paths
PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DATA = PROJECT_ROOT / "data" / "raw"
REPORTS = PROJECT_ROOT / "reports"

REPORTS.mkdir(parents=True, exist_ok=True)

# 2. Create a list for investigation results
duplicate_results = []

# 3. Investigate all CSV datasets
for file in sorted(RAW_DATA.glob("*.csv")):

    df = pd.read_csv(file)

    total_rows = len(df)

    # Count duplicate rows beyond the first occurrence
    duplicate_count = df.duplicated().sum()

    # Identify all records involved in duplication
    duplicate_group_rows = df.duplicated(
        keep=False
    ).sum()

    # Calculate duplicate percentage
    duplicate_percentage = (
        duplicate_count / total_rows * 100
        if total_rows > 0 else 0
    )

    # Calculate potential remaining rows
    potential_remaining = total_rows - duplicate_count

    # Store investigation results
    duplicate_results.append({
        "Dataset": file.stem,
        "Total_Rows": total_rows,
        "Duplicate_Rows": duplicate_count,
        "Rows_In_Duplicate_Groups": duplicate_group_rows,
        "Duplicate_Percentage": round(
            duplicate_percentage, 2
        ),
        "Potential_Remaining_Rows": potential_remaining,
        "Decision": (
            "Review before removal"
            if duplicate_count > 0
            else "No exact duplicates detected"
        )
    })

    print(f"\nDataset: {file.stem}")
    print("Total rows:", total_rows)
    print("Exact duplicate rows:", duplicate_count)
    print("Rows involved in duplication:",
          duplicate_group_rows)

# 4. Create the investigation report
duplicate_df = pd.DataFrame(duplicate_results)

# 5. Sort by number of duplicate records
duplicate_df = duplicate_df.sort_values(
    "Duplicate_Rows",
    ascending=False
)

# 6. Display the summary
print("\nDUPLICATE RECORD INVESTIGATION")
print("=" * 75)

print(duplicate_df[
    [
        "Dataset",
        "Total_Rows",
        "Duplicate_Rows",
        "Rows_In_Duplicate_Groups",
        "Potential_Remaining_Rows"
    ]
].to_string(index=False))

# 7. Calculate overall duplicate count
print("\nTotal exact duplicate rows:",
      duplicate_df["Duplicate_Rows"].sum())

# 8. Save the investigation report
output_file = REPORTS / "duplicate_records_report.csv"

duplicate_df.to_csv(
    output_file,
    index=False
)

print("\nDuplicate investigation completed.")
print("Report saved:", output_file)
print("No original records have been modified.")

