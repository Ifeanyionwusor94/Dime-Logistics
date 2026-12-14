
# ============================================================
# DIME LOGISTICS - INTERCITY TRANSIT PROJECT
# Stage 7: Composite Key Investigation
# Purpose: Investigate candidate record identifiers
# ============================================================

from pathlib import Path
import pandas as pd


# 1. Define project directories

PROJECT_ROOT = Path(__file__).resolve().parent.parent

RAW_DATA = PROJECT_ROOT / "data" / "raw"
REPORTS = PROJECT_ROOT / "reports"

REPORTS.mkdir(parents=True, exist_ok=True)


# 2. Load relevant datasets

datasets = {
    "Shipments": pd.read_csv(
        RAW_DATA / "Shipments.csv"
    ),
    "Scan_Events": pd.read_csv(
        RAW_DATA / "Scan_Events.csv"
    ),
    "Delay_Log": pd.read_csv(
        RAW_DATA / "Delay_Log.csv"
    )
}


# 3. Define candidate keys for investigation

candidate_keys = {
    "Shipments": [
        ["Shipment_ID"],
        ["Shipment_ID", "Load_Batch_ID"]
    ],

    "Scan_Events": [
        ["Event_ID"],
        [
            "Shipment_ID",
            "Event_Type",
            "Event_DateTime"
        ],
        [
            "Shipment_ID",
            "Event_Type",
            "Hub_ID",
            "Event_DateTime"
        ]
    ],

    "Delay_Log": [
        ["Delay_ID"],
        ["Shipment_ID", "Delay_Reason"],
        [
            "Shipment_ID",
            "Delay_Reason",
            "Hours_Late_Recorded"
        ]
    ]
}


# 4. Create a container for investigation results

results = []


# 5. Investigate each candidate key

for dataset_name, keys in candidate_keys.items():

    raw_df = datasets[dataset_name]

    # Compare raw records and records after
    # hypothetical exact duplicate removal

    versions = {
        "Raw": raw_df,
        "Exact_Duplicates_Excluded": raw_df.drop_duplicates()
    }

    for version_name, df in versions.items():

        for key_columns in keys:

            total_rows = len(df)

            # Identify missing key values

            key_data = df[key_columns].copy()

            # Treat whitespace-only values as missing
            for column in key_columns:
                key_data[column] = (
                    key_data[column].astype("string")
                    .replace(r"^\s*$", pd.NA, regex=True)
                )

            missing_mask = key_data.isna().any(axis=1)

            missing_key_rows = missing_mask.sum()

            # Investigate complete key combinations

            complete_keys = key_data.loc[~missing_mask]

            unique_keys = len(
                complete_keys.drop_duplicates()
            )

            duplicate_key_rows = (
                complete_keys.duplicated().sum()
            )

            rows_in_duplicate_groups = (
                complete_keys.duplicated(keep=False).sum()
            )

            uniqueness_percentage = (
                unique_keys / total_rows * 100
                if total_rows > 0 else 0
            )

            # Determine technical suitability

            if total_rows == 0:
                decision = "Empty dataset"

            elif missing_key_rows > 0:
                decision = "Incomplete key"

            elif duplicate_key_rows > 0:
                decision = "Non-unique key"

            else:
                decision = "Technically unique - review required"

            # Store investigation results

            results.append({
                "Dataset": dataset_name,
                "Data_Version": version_name,
                "Candidate_Key": " + ".join(key_columns),
                "Total_Rows": total_rows,
                "Missing_Key_Rows": missing_key_rows,
                "Unique_Complete_Keys": unique_keys,
                "Duplicate_Key_Rows": duplicate_key_rows,
                "Rows_In_Duplicate_Groups":
                    rows_in_duplicate_groups,
                "Uniqueness_Percentage":
                    round(uniqueness_percentage, 2),
                "Proposed_Decision": decision
            })


# 6. Convert results into a DataFrame

report = pd.DataFrame(results)


# 7. Display investigation results

print("\n" + "=" * 70)
print("COMPOSITE KEY INVESTIGATION")
print("=" * 70)

print(
    report[
        [
            "Dataset",
            "Data_Version",
            "Candidate_Key",
            "Total_Rows",
            "Missing_Key_Rows",
            "Duplicate_Key_Rows",
            "Uniqueness_Percentage"
        ]
    ].to_string(index=False)
)


# 8. Display technically unique candidates

print("\n" + "=" * 70)
print("TECHNICALLY UNIQUE CANDIDATE KEYS")
print("=" * 70)

unique_candidates = report[
    report["Proposed_Decision"]
    == "Technically unique - review required"
]

if unique_candidates.empty:

    print("No technically unique candidate keys identified.")

else:

    print(
        unique_candidates[
            [
                "Dataset",
                "Data_Version",
                "Candidate_Key",
                "Uniqueness_Percentage"
            ]
        ].to_string(index=False)
    )


# 9. Save investigation report

output_file = REPORTS / "composite_key_investigation.csv"

report.to_csv(output_file, index=False)


# 10. Completion message

print("\nComposite key investigation completed.")
print("Report saved:", output_file)
print("No candidate keys have been formally approved.")
print("No original records have been modified.")
