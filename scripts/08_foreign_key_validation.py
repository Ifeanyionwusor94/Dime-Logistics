
"""
Dime Logistics - Intercity Transit Project
Stage 08: Foreign Key Validation

Purpose:
    Investigate referential integrity across datasets.

Author: Ifeanyi Onwusor
Role: Data Scientist
Group: 5

No original dataset records are modified.
All proposed relationships require business approval.
"""

from pathlib import Path
import pandas as pd


# 1. Define project directories

PROJECT_ROOT = Path(__file__).resolve().parent.parent

RAW_DIR = PROJECT_ROOT / "data" / "raw"
REPORT_DIR = PROJECT_ROOT / "reports"

REPORT_DIR.mkdir(parents=True, exist_ok=True)


# 2. Load all CSV datasets

datasets = {
    file.stem: pd.read_csv(file, dtype="string")
    for file in sorted(RAW_DIR.glob("*.csv"))
}

print("\nFOREIGN KEY VALIDATION")
print("=" * 70)

print("\nDatasets loaded:")

for name, df in datasets.items():
    print(f"{name}: {len(df):,} records")


# 3. Define proposed foreign key relationships

relationships = [
    ("Shipments", "Customer_ID",
     "Customer_Master", "Customer_ID"),

    ("Shipments", "Driver_ID",
     "Driver_Master", "Driver_ID"),

    ("Shipments", "Carrier_ID",
     "Carrier_Master", "Carrier_ID"),

    ("Shipments", "Lane_ID",
     "Lane_Master", "Lane_ID"),

    ("Shipments", "Origin_Hub_ID",
     "Hub_Master", "Hub_ID"),

    ("Shipments", "Destination_Hub_ID",
     "Hub_Master", "Hub_ID"),

    ("Scan_Events", "Shipment_ID",
     "Shipments", "Shipment_ID"),

    ("Scan_Events", "Hub_ID",
     "Hub_Master", "Hub_ID"),

    ("Delay_Log", "Shipment_ID",
     "Shipments", "Shipment_ID"),

    ("Lane_Master", "Origin_Hub_ID",
     "Hub_Master", "Hub_ID"),

    ("Lane_Master", "Destination_Hub_ID",
     "Hub_Master", "Hub_ID"),

    ("Hub_Staffing_Weekly", "Hub_ID",
     "Hub_Master", "Hub_ID"),

    ("Weather_Daily", "Hub_ID",
     "Hub_Master", "Hub_ID"),
]


# 4. Define identifier preparation functions

def prepare_ids(series):
    """Treat null and whitespace-only values as missing."""
    values = series.astype("string")

    return values.mask(
        values.str.strip().eq("").fillna(False)
    )


def normalise_ids(series):
    """Test formatting corrections without modifying data."""
    return prepare_ids(series).str.strip().str.upper()


# 5. Create result containers

results = []
unmatched_records = []


# 6. Investigate each proposed relationship

for child_name, foreign_key, parent_name, primary_key in relationships:

    relationship = (
        f"{child_name}.{foreign_key} -> "
        f"{parent_name}.{primary_key}"
    )

    print(f"\nChecking: {relationship}")

    # Check that both datasets exist

    if child_name not in datasets or parent_name not in datasets:
        results.append({
            "Relationship": relationship,
            "Status": "Dataset not found"
        })
        continue

    child = datasets[child_name]
    parent_raw = datasets[parent_name]

    # Exclude exact parent duplicates in memory only

    parent = parent_raw.drop_duplicates()

    # Check that the required columns exist

    if foreign_key not in child.columns or primary_key not in parent.columns:
        results.append({
            "Relationship": relationship,
            "Status": "Column not found - review schema"
        })
        continue

    # Prepare identifiers

    child_ids = prepare_ids(child[foreign_key])
    parent_ids = prepare_ids(parent[primary_key])

    parent_values = set(parent_ids.dropna())

    total_rows = len(child)

    # Identify missing foreign keys

    missing_mask = child_ids.isna()

    missing_count = int(missing_mask.sum())

    non_null_count = total_rows - missing_count

    # Identify matched and unmatched foreign keys

    matched_mask = (
        child_ids.notna()
        & child_ids.isin(parent_values)
    )

    unmatched_mask = (
        child_ids.notna()
        & ~child_ids.isin(parent_values)
    )

    matched_count = int(matched_mask.sum())
    unmatched_count = int(unmatched_mask.sum())

    # Investigate potential formatting corrections

    normalised_child = normalise_ids(child_ids)
    normalised_parent = normalise_ids(parent_ids)

    normalised_parent_values = set(
        normalised_parent.dropna()
    )

    recoverable_mask = (
        unmatched_mask
        & normalised_child.isin(normalised_parent_values)
    )

    recoverable_count = int(recoverable_mask.sum())

    unresolved_count = (
        unmatched_count - recoverable_count
    )

    # Investigate parent key quality

    parent_missing = int(parent_ids.isna().sum())

    parent_duplicate_keys = int(
        parent_ids.dropna().duplicated().sum()
    )

    normalised_parent_duplicates = int(
        normalised_parent.dropna().duplicated().sum()
    )

    parent_exact_duplicates = (
        len(parent_raw) - len(parent)
    )

    # Calculate match rate among non-null foreign keys

    match_rate = (
        round(matched_count / non_null_count * 100, 2)
        if non_null_count > 0
        else None
    )

    # Assign preliminary investigation status

    if parent_missing > 0 or parent_duplicate_keys > 0:
        status = "Parent key quality issue"

    elif unmatched_count > 0:
        status = "Unmatched identifiers - review required"

    elif missing_count > 0:
        status = "Missing foreign keys - review required"

    elif parent_exact_duplicates > 0:
        status = "Matched - parent duplicate approval pending"

    elif total_rows == 0:
        status = "Empty child dataset - review required"

    else:
        status = "Technically matched - approval pending"

    # Confirm that all child rows are accounted for

    assert total_rows == (
        missing_count + matched_count + unmatched_count
    )

    # Store summary results

    results.append({
        "Relationship": relationship,
        "Child_Dataset": child_name,
        "Foreign_Key": foreign_key,
        "Parent_Dataset": parent_name,
        "Parent_Key": primary_key,
        "Total_Child_Rows": total_rows,
        "Missing_Foreign_Keys": missing_count,
        "Non_Null_Foreign_Keys": non_null_count,
        "Matched_Rows": matched_count,
        "Unmatched_Rows": unmatched_count,
        "Distinct_Unmatched_IDs": int(
            child_ids[unmatched_mask].nunique()
        ),
        "Potentially_Recoverable_By_Normalisation":
            recoverable_count,
        "Unresolved_After_Normalisation":
            unresolved_count,
        "Parent_Exact_Duplicates": parent_exact_duplicates,
        "Parent_Missing_Keys": parent_missing,
        "Parent_Duplicate_Keys": parent_duplicate_keys,
        "Normalised_Parent_Duplicate_Keys":
            normalised_parent_duplicates,
        "Match_Rate_Percentage": match_rate,
        "Status": status
    })

    # Record unmatched identifiers for local investigation

    unmatched_ids = child_ids[unmatched_mask]

    for identifier, count in unmatched_ids.value_counts().items():

        normalised_id = identifier.strip().upper()

        unmatched_records.append({
            "Relationship": relationship,
            "Unmatched_ID": identifier,
            "Affected_Rows": int(count),
            "Normalised_ID": normalised_id,
            "Potential_Format_Match":
                normalised_id in normalised_parent_values
        })


# 7. Create investigation reports

summary_report = pd.DataFrame(results)

exception_report = pd.DataFrame(
    unmatched_records,
    columns=[
        "Relationship",
        "Unmatched_ID",
        "Affected_Rows",
        "Normalised_ID",
        "Potential_Format_Match"
    ]
)


# 8. Save reports

summary_file = REPORT_DIR / "foreign_key_validation.csv"

exception_file = (
    REPORT_DIR / "foreign_key_unmatched_identifiers.csv"
)

summary_report.to_csv(summary_file, index=False)

exception_report.to_csv(exception_file, index=False)


# 9. Display investigation summary

print("\n" + "=" * 70)
print("FOREIGN KEY INVESTIGATION SUMMARY")
print("=" * 70)

display_columns = [
    "Relationship",
    "Missing_Foreign_Keys",
    "Matched_Rows",
    "Unmatched_Rows",
    "Match_Rate_Percentage",
    "Status"
]

available_columns = [
    col for col in display_columns
    if col in summary_report.columns
]

print(
    summary_report[available_columns]
    .to_string(index=False)
)


# 10. Display completion message

print("\n" + "=" * 70)
print("Foreign key investigation completed.")
print("Relationships investigated:", len(results))
print("Summary report:", summary_file)
print("Exception report:", exception_file)
print("No original records have been modified.")
print("No relationships have been formally approved.")

