
from pathlib import Path
import pandas as pd
import numpy as np

# ==================================================
# STAGE 11: PROVISIONAL MODELLING DATASET PREPARATION
# Dime Logistics - Group 5
# Jira: G5ITP-31
# ==================================================

ROOT_DIR = Path(__file__).resolve().parents[1]

RAW_DIR = ROOT_DIR / "data" / "raw"
PROCESSED_DIR = ROOT_DIR / "data" / "processed"
REPORTS_DIR = ROOT_DIR / "reports"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
REPORTS_DIR.mkdir(parents=True, exist_ok=True)

# Stage 9D reference population
EXPECTED_UNIQUE_SHIPMENTS = 9004
EXPECTED_ELIGIBLE_SHIPMENTS = 8646
EXPECTED_ON_TIME = 7097
EXPECTED_LATE = 1549

# Approved prototype specification
COHORT_START = pd.Timestamp("2026-01-01")
OBSERVATION_CUTOFF = pd.Timestamp(
    "2026-09-30 23:59:59"
)
DEADLINE_HOUR = 18

# Stage 10B provisional baseline allowlist
BASELINE_FEATURES = [
    "Service_Level",
    "Weight_kg",
    "Parcel_Count",
    "Promised_Transit_Days",
    "Pickup_Hour",
    "Pickup_DayOfWeek",
    "Pickup_Month",
    "Is_Weekend",
    "Weight_Per_Parcel",
    "Hours_Until_Deadline",
]

TARGET_COLUMN = "Late_Delivery"

# Model fitting is outside Stage 11 scope
MODEL_TRAINING_ENABLED = False

print("=" * 65)
print("STAGE 11: PROVISIONAL MODELLING DATASET")
print("=" * 65)

print(f"Project directory: {ROOT_DIR}")
print(f"Expected eligible shipments: {EXPECTED_ELIGIBLE_SHIPMENTS}")
print(f"Expected on-time shipments: {EXPECTED_ON_TIME}")
print(f"Expected late shipments: {EXPECTED_LATE}")
print(f"Provisional predictors: {len(BASELINE_FEATURES)}")
print(f"Observation cutoff: {OBSERVATION_CUTOFF}")
print(f"Model training enabled: {MODEL_TRAINING_ENABLED}")

# Confirm configuration consistency
assert EXPECTED_ON_TIME + EXPECTED_LATE == EXPECTED_ELIGIBLE_SHIPMENTS
assert len(BASELINE_FEATURES) == 10
assert len(set(BASELINE_FEATURES)) == 10
assert TARGET_COLUMN not in BASELINE_FEATURES
assert MODEL_TRAINING_ENABLED is False

print("\nStage 11 configuration checks passed.")


# ==================================================
# PART B: LOAD AND VALIDATE HISTORICAL LABELS
# ==================================================

print("\n" + "=" * 65)
print("PART B: HISTORICAL LABEL VALIDATION")
print("=" * 65)

LABEL_PATH = (
    REPORTS_DIR / "corrected_historical_labels.csv"
)

CHECKS_PATH = (
    REPORTS_DIR / "timestamp_reconciliation_checks.csv"
)

ALLOWLIST_PATH = (
    REPORTS_DIR / "baseline_feature_allowlist.csv"
)

SUMMARY_PATH = (
    REPORTS_DIR / "corrected_prediction_target_summary.csv"
)

# --------------------------------------------------
# 1. Verify required input files
# --------------------------------------------------

for path in [
    LABEL_PATH,
    CHECKS_PATH,
    ALLOWLIST_PATH,
    SUMMARY_PATH
]:
    if not path.is_file():
        raise FileNotFoundError(
            f"Required input missing: {path}"
        )

    print(f"Input available: {path.name}")

# --------------------------------------------------
# 2. Confirm Stage 9D validation results
# --------------------------------------------------

stage9d_checks = pd.read_csv(CHECKS_PATH)

assert len(stage9d_checks) == 20
assert stage9d_checks["Validation_Check"].is_unique
assert stage9d_checks["Result"].eq("PASS").all(), (
    "Stage 9D contains unresolved validation checks."
)

print("\nStage 9D checks: 20/20 PASS")

# --------------------------------------------------
# 3. Load corrected shipment-level labels
# --------------------------------------------------

labels = pd.read_csv(
    LABEL_PATH,
    dtype={"Shipment_ID": str}
)

required_columns = [
    "Shipment_ID",
    "Pickup_DateTime",
    "Delivery_DateTime",
    "Promised_Delivery_Date",
    "Pickup_Corrected",
    "Actual_Corrected",
    "Deadline",
    "Actual_Source",
    "Swap_Verified",
    "Previous_Eligible_Reconstructed",
    "OTD_Eligible",
    "Late_Delivery"
]

missing_columns = set(required_columns) - set(
    labels.columns
)

if missing_columns:
    raise ValueError(
        f"Missing label columns: {missing_columns}"
    )

print("\nHISTORICAL LABEL DATASET")
print(f"Rows: {len(labels)}")
print(f"Columns: {len(labels.columns)}")

# --------------------------------------------------
# 4. Convert reconciled timestamps
# --------------------------------------------------

timestamp_columns = [
    "Pickup_Corrected",
    "Actual_Corrected",
    "Deadline"
]

for column in timestamp_columns:

    labels[column] = pd.to_datetime(
        labels[column],
        format="ISO8601",
        errors="coerce"
    )

# --------------------------------------------------
# 5. Validate target and shipment identifiers
# --------------------------------------------------

labels[TARGET_COLUMN] = pd.to_numeric(
    labels[TARGET_COLUMN],
    errors="coerce"
)

valid_ids = (
    labels["Shipment_ID"].notna()
    & labels["Shipment_ID"].fillna("").str.strip().ne("")
)

eligible_flags = (
    labels["OTD_Eligible"]
    .astype(str)
    .str.strip()
    .str.lower()
    .eq("true")
)

on_time_count = int(
    labels[TARGET_COLUMN].eq(0).sum()
)

late_count = int(
    labels[TARGET_COLUMN].eq(1).sum()
)

late_rate = late_count / len(labels) * 100

# --------------------------------------------------
# 6. Validate chronological consistency
# --------------------------------------------------

pickup = labels["Pickup_Corrected"]
actual = labels["Actual_Corrected"]
deadline = labels["Deadline"]

cohort_end = pd.Timestamp("2026-10-01")

# Independent verification of existing labels.
# Do not overwrite Stage 9D target values.

expected_target = actual.gt(deadline).astype(int)

# --------------------------------------------------
# 7. Validate timestamp correction lineage
# --------------------------------------------------

source_counts = labels["Actual_Source"].value_counts()

original_actual = int(
    source_counts.get("Original_Actual", 0)
)

missing_recovery = int(
    source_counts.get(
        "Missing_Actual_Scan_Recovery", 0
    )
)

verified_swaps = int(
    source_counts.get(
        "Verified_Timestamp_Swap", 0
    )
)

# --------------------------------------------------
# 8. Reconcile the Stage 9D summary
# --------------------------------------------------

summary = pd.read_csv(SUMMARY_PATH, dtype=str)

assert summary["Metric"].is_unique

summary_values = summary.set_index(
    "Metric"
)["Value"].to_dict()

# --------------------------------------------------
# 9. Historical label validation checks
# --------------------------------------------------

label_checks = {

    "Expected_Eligible_8646":
        len(labels) == EXPECTED_ELIGIBLE_SHIPMENTS,

    "Shipment_IDs_Not_Missing":
        valid_ids.all(),

    "Shipment_IDs_Unique":
        labels["Shipment_ID"].is_unique,

    "All_Records_OTD_Eligible":
        eligible_flags.all(),

    "Target_Is_Binary":
        labels[TARGET_COLUMN].isin([0, 1]).all(),

    "Expected_On_Time_7097":
        on_time_count == EXPECTED_ON_TIME,

    "Expected_Late_1549":
        late_count == EXPECTED_LATE,

    "Target_Counts_Reconcile":
        on_time_count + late_count == len(labels),

    "Corrected_Timestamps_Complete":
        labels[timestamp_columns].notna().all().all(),

    "Pickup_Within_Cohort":
        (
            pickup.ge(COHORT_START)
            & pickup.lt(cohort_end)
        ).all(),

    "Actual_Not_Before_Pickup":
        actual.ge(pickup).all(),

    "Actual_Within_Observation_Cutoff":
        actual.le(OBSERVATION_CUTOFF).all(),

    "Deadline_Not_Before_Pickup":
        deadline.ge(pickup).all(),

    "Deadline_Exactly_1800":
        deadline.eq(
            deadline.dt.normalize()
            + pd.Timedelta(hours=DEADLINE_HOUR)
        ).all(),

    "Target_Matches_Deadline_Rule":
        labels[TARGET_COLUMN].eq(
            expected_target
        ).all(),

    "Original_Actual_8574":
        original_actual == 8574,

    "Missing_Actual_Recovery_60":
        missing_recovery == 60,

    "Verified_Swaps_12":
        verified_swaps == 12,

    "Correction_Lineage_Reconciles":
        (
            original_actual
            + missing_recovery
            + verified_swaps
        ) == len(labels),

    "Stage9D_Summary_Reconciles":
        (
            int(summary_values["Unique_Shipments"])
            == EXPECTED_UNIQUE_SHIPMENTS

            and int(summary_values["Eligible_Shipments"])
            == len(labels)

            and int(summary_values["Excluded_Shipments"])
            == EXPECTED_UNIQUE_SHIPMENTS - len(labels)

            and int(summary_values["On_Time"])
            == on_time_count

            and int(summary_values["Late"])
            == late_count

            and int(summary_values["Deadline_Hour"])
            == DEADLINE_HOUR

            and pd.Timestamp(
                summary_values["Observation_Cutoff"]
            ) == OBSERVATION_CUTOFF
        )
}

validation_results = pd.DataFrame([
    {
        "Validation_Check": name,
        "Result": "PASS" if passed else "REVIEW"
    }
    for name, passed in label_checks.items()
])

print("\nHISTORICAL LABEL VALIDATION CHECKS")
print(validation_results.to_string(index=False))

passed_count = int(
    validation_results["Result"].eq("PASS").sum()
)

failed_count = len(validation_results) - passed_count

print(f"\nChecks passed: {passed_count}")
print(f"Checks requiring review: {failed_count}")

# Save aggregate validation evidence.

validation_results.to_csv(
    REPORTS_DIR / "stage11_historical_label_checks.csv",
    index=False
)

if failed_count > 0:
    raise ValueError(
        "Historical label validation failed. "
        "Do not proceed to feature construction."
    )

# --------------------------------------------------
# 10. Historical label summary
# --------------------------------------------------

label_summary = pd.DataFrame([
    {
        "Metric": "Eligible_Shipments",
        "Value": len(labels)
    },
    {
        "Metric": "On_Time",
        "Value": on_time_count
    },
    {
        "Metric": "Late",
        "Value": late_count
    },
    {
        "Metric": "Late_Rate_Percent",
        "Value": round(late_rate, 4)
    },
    {
        "Metric": "Original_Actual",
        "Value": original_actual
    },
    {
        "Metric": "Missing_Actual_Recovery",
        "Value": missing_recovery
    },
    {
        "Metric": "Verified_Timestamp_Swaps",
        "Value": verified_swaps
    }
])

label_summary.to_csv(
    REPORTS_DIR / "stage11_historical_label_summary.csv",
    index=False
)

print("\nHISTORICAL LABEL SUMMARY")
print(label_summary.to_string(index=False))

print("\nFINAL STATUS - PART B")
print("Historical labels reconciled: Yes")
print("Original target labels modified: No")
print("Raw data modified: No")
print("Features constructed: No")
print("Model trained: No")
print("Formal dataset approval: Pending")



# ==================================================
# PART C1: SHIPMENT FEATURE INTEGRATION
# ==================================================

print("\n" + "=" * 65)
print("PART C1: SHIPMENT FEATURE INTEGRATION")
print("=" * 65)

# --------------------------------------------------
# 1. Validate Stage 10B baseline allowlist
# --------------------------------------------------

allowlist = pd.read_csv(ALLOWLIST_PATH)

print("\nBASELINE ALLOWLIST COLUMNS")
print(allowlist.columns.tolist())

# Identify the column containing the feature names
feature_name_columns = [
    column for column in allowlist.columns
    if set(
        allowlist[column].dropna().astype(str)
    ) == set(BASELINE_FEATURES)
]

if len(feature_name_columns) != 1:
    raise ValueError(
        "Unable to uniquely identify the "
        "baseline feature name column."
    )

allowlist_features = allowlist[
    feature_name_columns[0]
].astype(str).tolist()

assert len(allowlist_features) == 10
assert len(set(allowlist_features)) == 10

assert set(allowlist_features) == set(
    BASELINE_FEATURES
)

print("Stage 10B allowlist validated: Yes")

# --------------------------------------------------
# 2. Load original shipment records
# --------------------------------------------------

SHIPMENTS_PATH = RAW_DIR / "Shipments.csv"

if not SHIPMENTS_PATH.is_file():
    raise FileNotFoundError(SHIPMENTS_PATH)

shipments_raw = pd.read_csv(
    SHIPMENTS_PATH,
    dtype={"Shipment_ID": str}
)

raw_count = len(shipments_raw)

print("\nORIGINAL SHIPMENT DATA")
print(f"Rows: {raw_count}")
print(f"Columns: {len(shipments_raw.columns)}")

# --------------------------------------------------
# 3. Remove exact duplicate records in memory
# --------------------------------------------------

shipments_unique = (
    shipments_raw
    .drop_duplicates()
    .copy()
)

duplicates_removed = (
    raw_count - len(shipments_unique)
)

print(f"Exact duplicates removed: {duplicates_removed}")
print(f"Unique records: {len(shipments_unique)}")

assert raw_count == 9029
assert duplicates_removed == 25
assert len(shipments_unique) == 9004

assert shipments_unique["Shipment_ID"].notna().all()

assert (
    shipments_unique["Shipment_ID"]
    .str.strip()
    .ne("")
    .all()
)

assert shipments_unique["Shipment_ID"].is_unique

# --------------------------------------------------
# 4. Select original scoring-time candidate fields
# --------------------------------------------------

DIRECT_FEATURES = [
    "Service_Level",
    "Weight_kg",
    "Parcel_Count",
    "Promised_Transit_Days"
]

source_columns = [
    "Shipment_ID",
    "Pickup_DateTime",
    "Promised_Delivery_Date"
] + DIRECT_FEATURES

missing_source_columns = (
    set(source_columns)
    - set(shipments_unique.columns)
)

if missing_source_columns:
    raise ValueError(
        f"Missing source fields: "
        f"{missing_source_columns}"
    )

shipment_features = (
    shipments_unique[source_columns]
    .copy()
    .rename(columns={
        "Pickup_DateTime":
            "Pickup_DateTime_Raw",

        "Promised_Delivery_Date":
            "Promised_Delivery_Date_Raw"
    })
)

# --------------------------------------------------
# 5. Join historical labels to original shipments
# --------------------------------------------------

integrated = labels.merge(
    shipment_features,
    on="Shipment_ID",
    how="left",
    validate="one_to_one",
    indicator=True
)

matched_count = int(
    integrated["_merge"].eq("both").sum()
)

unmatched_count = int(
    integrated["_merge"].ne("both").sum()
)

print("\nSHIPMENT INTEGRATION RESULTS")
print(f"Historical label records: {len(labels)}")
print(f"Integrated records: {len(integrated)}")
print(f"Matched shipments: {matched_count}")
print(f"Unmatched shipments: {unmatched_count}")

# --------------------------------------------------
# 6. Verify original timestamp evidence
# --------------------------------------------------

def original_values_match(left, right):
    left = left.astype("string")
    right = right.astype("string")

    return (
        left.eq(right).fillna(False)
        | (left.isna() & right.isna())
    )

pickup_matches = original_values_match(
    integrated["Pickup_DateTime"],
    integrated["Pickup_DateTime_Raw"]
)

promise_matches = original_values_match(
    integrated["Promised_Delivery_Date"],
    integrated["Promised_Delivery_Date_Raw"]
)

# --------------------------------------------------
# 7. Validate the integration
# --------------------------------------------------

integration_checks = {

    "Raw_Shipments_9029":
        raw_count == 9029,

    "Exact_Duplicates_25":
        duplicates_removed == 25,

    "Unique_Shipments_9004":
        len(shipments_unique) == 9004,

    "Unique_Source_Shipment_IDs":
        shipments_unique["Shipment_ID"].is_unique,

    "Expected_Integrated_8646":
        len(integrated) == 8646,

    "All_Historical_Labels_Matched":
        matched_count == len(labels),

    "No_Unmatched_Shipments":
        unmatched_count == 0,

    "Integrated_IDs_Unique":
        integrated["Shipment_ID"].is_unique,

    "Original_Pickup_Evidence_Matches":
        pickup_matches.all(),

    "Original_Promise_Evidence_Matches":
        promise_matches.all(),

    "On_Time_Count_Preserved":
        integrated[TARGET_COLUMN].eq(0).sum() == 7097,

    "Late_Count_Preserved":
        integrated[TARGET_COLUMN].eq(1).sum() == 1549,

    "Baseline_Allowlist_Matches":
        set(allowlist_features) == set(BASELINE_FEATURES),

    "Four_Direct_Features_Available":
        set(DIRECT_FEATURES).issubset(
            integrated.columns
        )
}

integration_results = pd.DataFrame([
    {
        "Validation_Check": name,
        "Result": "PASS" if passed else "REVIEW"
    }
    for name, passed in integration_checks.items()
])

print("\nINTEGRATION VALIDATION CHECKS")
print(integration_results.to_string(index=False))

integration_results.to_csv(
    REPORTS_DIR / "stage11_integration_checks.csv",
    index=False
)

integration_passed = int(
    integration_results["Result"].eq("PASS").sum()
)

integration_failed = (
    len(integration_results) - integration_passed
)

print(f"\nIntegration checks passed: {integration_passed}")
print(f"Integration checks requiring review: {integration_failed}")

if integration_failed:
    raise ValueError(
        "Shipment integration failed. "
        "Do not proceed to feature engineering."
    )

integrated = integrated.drop(columns="_merge")

# --------------------------------------------------
# 8. Export aggregate integration summary
# --------------------------------------------------

integration_summary = pd.DataFrame([
    {"Metric": "Raw_Shipments", "Value": raw_count},
    {"Metric": "Exact_Duplicates_Removed",
     "Value": duplicates_removed},
    {"Metric": "Unique_Shipments",
     "Value": len(shipments_unique)},
    {"Metric": "Historical_Labels",
     "Value": len(labels)},
    {"Metric": "Integrated_Shipments",
     "Value": len(integrated)},
    {"Metric": "Matched_Shipments",
     "Value": matched_count},
    {"Metric": "Unmatched_Shipments",
     "Value": unmatched_count},
    {"Metric": "Direct_Feature_Candidates",
     "Value": len(DIRECT_FEATURES)},
    {"Metric": "On_Time",
     "Value": int(integrated[TARGET_COLUMN].eq(0).sum())},
    {"Metric": "Late",
     "Value": int(integrated[TARGET_COLUMN].eq(1).sum())}
])

integration_summary.to_csv(
    REPORTS_DIR / "stage11_integration_summary.csv",
    index=False
)

print("\nINTEGRATION SUMMARY")
print(integration_summary.to_string(index=False))

print("\nFINAL STATUS - PART C1")
print("Shipment integration completed: Yes")
print("Historical target modified: No")
print("Raw data modified: No")
print("Engineered features calculated: No")
print("Scoring-time availability verified: No")
print("Model trained: No")
print("Formal dataset approval: Pending")




# ==================================================
# PART C2: PROVISIONAL FEATURE ENGINEERING
# ==================================================

import re

print("\n" + "=" * 65)
print("PART C2: PROVISIONAL FEATURE ENGINEERING")
print("=" * 65)

features = integrated.copy()

# --------------------------------------------------
# 1. Parse original timestamps independently
# --------------------------------------------------

def parse_original_timestamp(value):

    if pd.isna(value):
        return pd.NaT

    value = str(value).strip()

    if not value:
        return pd.NaT

    # Do not silently resolve ambiguous slash dates.
    slash_match = re.match(
        r"^(\d{1,2})/(\d{1,2})/(\d{4})(?:\s|$)",
        value
    )

    if slash_match:

        first = int(slash_match.group(1))
        second = int(slash_match.group(2))

        if (
            first <= 12
            and second <= 12
            and first != second
        ):
            return pd.NaT

    # Explicit supported timestamp formats.
    formats = [
        "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%d %H:%M",
        "%Y-%m-%dT%H:%M:%S",
        "%Y-%m-%dT%H:%M",
        "%Y-%m-%d",
        "%Y.%m.%d %H:%M:%S",
        "%Y.%m.%d %H:%M",
        "%Y.%m.%d",
        "%d/%m/%Y %H:%M:%S",
        "%d/%m/%Y %H:%M",
        "%d/%m/%Y",
        "%d %b %Y %I:%M %p",
        "%d %B %Y %I:%M %p",
        "%b %d, %Y %I:%M %p",
        "%B %d, %Y %I:%M %p",
        "%b %d %Y %I:%M %p",
        "%B %d %Y %I:%M %p",
        "%d-%b-%Y %I:%M %p",
        "%d-%b-%Y %H:%M",
        "%d-%b-%Y",
        "%d %b %Y",
        "%d %B %Y"
    ]

    for date_format in formats:

        parsed = pd.to_datetime(
            value,
            format=date_format,
            errors="coerce"
        )

        if pd.notna(parsed):
            return parsed

    return pd.NaT


features["Pickup_Original_Parsed"] = pd.to_datetime(
    features["Pickup_DateTime_Raw"].map(
        parse_original_timestamp
    )
)

features["Promise_Original_Parsed"] = pd.to_datetime(
    features["Promised_Delivery_Date_Raw"].map(
        parse_original_timestamp
    )
)

# A pickup must contain an explicit time component.
# A date-only value must not become midnight by default.

pickup_has_time = (
    features["Pickup_DateTime_Raw"]
    .astype("string")
    .str.contains(
        r"\d{1,2}:\d{2}",
        regex=True,
        na=False
    )
)

features["Pickup_Original_Parsed"] = (
    features["Pickup_Original_Parsed"]
    .where(pickup_has_time)
)

# --------------------------------------------------
# 2. Construct original promised deadline
# --------------------------------------------------

features["Deadline_Original_Parsed"] = (
    features["Promise_Original_Parsed"]
    .dt.normalize()
    + pd.Timedelta(hours=DEADLINE_HOUR)
)

pickup_original = features[
    "Pickup_Original_Parsed"
]

deadline_original = features[
    "Deadline_Original_Parsed"
]

# --------------------------------------------------
# 3. Compare original and corrected timestamps
# --------------------------------------------------
# These comparisons are audit information only.
# Do not substitute corrected values into predictors.

features["Pickup_Comparison_Matches"] = (
    pickup_original.notna()
    & pickup_original.eq(
        features["Pickup_Corrected"]
    )
)

features["Deadline_Comparison_Matches"] = (
    deadline_original.notna()
    & deadline_original.eq(
        features["Deadline"]
    )
)

pickup_parse_failures = int(
    pickup_original.isna().sum()
)

promise_parse_failures = int(
    deadline_original.isna().sum()
)

pickup_mismatches = int(
    (
        pickup_original.notna()
        & ~features["Pickup_Comparison_Matches"]
    ).sum()
)

deadline_mismatches = int(
    (
        deadline_original.notna()
        & ~features["Deadline_Comparison_Matches"]
    ).sum()
)

print("\nORIGINAL TIMESTAMP REVIEW")
print(f"Pickup parse failures: {pickup_parse_failures}")
print(f"Promise parse failures: {promise_parse_failures}")
print(f"Pickup comparison mismatches: {pickup_mismatches}")
print(f"Deadline comparison mismatches: {deadline_mismatches}")

# --------------------------------------------------
# 4. Standardize direct feature candidates
# --------------------------------------------------

features["Service_Level"] = (
    features["Service_Level"]
    .astype("string")
    .str.strip()
    .replace("", pd.NA)
)

numeric_direct_features = [
    "Weight_kg",
    "Parcel_Count",
    "Promised_Transit_Days"
]

for column in numeric_direct_features:

    features[column] = pd.to_numeric(
        features[column],
        errors="coerce"
    )

    features[column] = features[column].replace(
        [np.inf, -np.inf],
        np.nan
    )

# Identify invalid numerical values.

invalid_weight = (
    features["Weight_kg"].lt(0)
)

invalid_parcels = (
    features["Parcel_Count"].le(0)
    | features["Parcel_Count"].mod(1).ne(0)
) & features["Parcel_Count"].notna()

invalid_transit = (
    features["Promised_Transit_Days"].lt(0)
)

# Invalid values become missing in the working copy.
# Original source records remain unchanged.

features.loc[
    invalid_weight,
    "Weight_kg"
] = np.nan

features.loc[
    invalid_parcels,
    "Parcel_Count"
] = np.nan

features.loc[
    invalid_transit,
    "Promised_Transit_Days"
] = np.nan

# --------------------------------------------------
# 5. Construct pickup calendar features
# --------------------------------------------------

features["Pickup_Hour"] = (
    pickup_original.dt.hour
    .astype("Int64")
)

features["Pickup_DayOfWeek"] = (
    pickup_original.dt.dayofweek
    .astype("Int64")
)

features["Pickup_Month"] = (
    pickup_original.dt.month
    .astype("Int64")
)

features["Is_Weekend"] = (
    features["Pickup_DayOfWeek"]
    .ge(5)
    .astype("Int64")
)

# --------------------------------------------------
# 6. Construct weight per parcel
# --------------------------------------------------

valid_weight_and_parcels = (
    features["Weight_kg"].notna()
    & features["Parcel_Count"].gt(0)
)

features["Weight_Per_Parcel"] = (
    features["Weight_kg"]
    / features["Parcel_Count"]
).where(valid_weight_and_parcels)

features["Weight_Per_Parcel"] = (
    features["Weight_Per_Parcel"]
    .replace([np.inf, -np.inf], np.nan)
)

# --------------------------------------------------
# 7. Construct hours until deadline
# --------------------------------------------------

hours_until_deadline = (
    deadline_original - pickup_original
).dt.total_seconds() / 3600

negative_deadline_hours = int(
    hours_until_deadline.lt(0).sum()
)

features["Hours_Until_Deadline"] = (
    hours_until_deadline.where(
        hours_until_deadline.ge(0)
    )
)

# --------------------------------------------------
# 8. Create provisional predictor matrix
# --------------------------------------------------

X_provisional = features[
    BASELINE_FEATURES
].copy()

y_provisional = features[
    TARGET_COLUMN
].copy()

# No imputation, encoding, scaling or fitting.

# --------------------------------------------------
# 9. Generate feature quality report
# --------------------------------------------------

quality_records = []

for column in BASELINE_FEATURES:

    series = X_provisional[column]

    missing_count = int(
        series.isna().sum()
    )

    is_numeric = pd.api.types.is_numeric_dtype(
        series
    )

    quality_records.append({

        "Feature": column,

        "Data_Type": str(series.dtype),

        "Total_Records": len(series),

        "Missing_Values": missing_count,

        "Missing_Percentage": round(
            missing_count / len(series) * 100,
            4
        ),

        "Unique_Values": int(
            series.nunique(dropna=True)
        ),

        "Minimum": (
            series.min()
            if is_numeric else None
        ),

        "Maximum": (
            series.max()
            if is_numeric else None
        ),

        "Mean": (
            series.mean()
            if is_numeric else None
        ),

        "Scoring_Time_Approval": "Pending"
    })

feature_quality = pd.DataFrame(
    quality_records
)

print("\nFEATURE QUALITY REPORT")

print(
    feature_quality[
        [
            "Feature",
            "Missing_Values",
            "Missing_Percentage",
            "Unique_Values",
            "Minimum",
            "Maximum"
        ]
    ].to_string(index=False)
)

# --------------------------------------------------
# 10. Validate engineered feature ranges
# --------------------------------------------------

def valid_range(series, minimum, maximum=None):

    observed = series.dropna()

    lower_valid = observed.ge(minimum).all()

    if maximum is None:
        return bool(lower_valid)

    return bool(
        lower_valid
        and observed.le(maximum).all()
    )


forbidden_predictors = {
    "Shipment_ID",
    "Late_Delivery",
    "Delivery_DateTime",
    "Delivery_Status",
    "Actual_Corrected",
    "Actual_Source",
    "Swap_Verified",
    "OTD_Eligible",
    "Pickup_Corrected",
    "Previous_Eligible_Reconstructed",
    "Delay_Reason",
    "Hours_Late_Recorded",
    "Event_DateTime",
    "Actual_Avg_Headcount",
    "Overtime_Hours",
    "Load_Batch_ID"
}

numeric_predictors = X_provisional.drop(
    columns="Service_Level"
)

finite_values = np.isfinite(
    numeric_predictors.to_numpy(
        dtype=float,
        na_value=np.nan
    )
) | numeric_predictors.isna().to_numpy()

engineering_checks = {

    "Historical_Population_Preserved":
        len(features) == 8646,

    "Ten_Provisional_Predictors":
        X_provisional.shape[1] == 10,

    "Exact_Allowlist_Order":
        X_provisional.columns.tolist()
        == BASELINE_FEATURES,

    "No_Forbidden_Predictors":
        not bool(
            forbidden_predictors
            & set(X_provisional.columns)
        ),

    "Predictor_Target_Row_Alignment":
        X_provisional.index.equals(
            y_provisional.index
        ),

    "Original_Target_Preserved":
        y_provisional.equals(
            integrated[TARGET_COLUMN]
        ),

    "Pickup_Hour_Valid":
        valid_range(
            features["Pickup_Hour"], 0, 23
        ),

    "Pickup_DayOfWeek_Valid":
        valid_range(
            features["Pickup_DayOfWeek"], 0, 6
        ),

    "Pickup_Month_Valid":
        valid_range(
            features["Pickup_Month"], 1, 12
        ),

    "Weekend_Indicator_Valid":
        features["Is_Weekend"]
        .dropna().isin([0, 1]).all(),

    "Weight_Per_Parcel_Nonnegative":
        valid_range(
            features["Weight_Per_Parcel"], 0
        ),

    "Deadline_Hours_Nonnegative":
        valid_range(
            features["Hours_Until_Deadline"], 0
        ),

    "Missing_Pickup_Not_Converted_To_Weekend":
        features.loc[
            pickup_original.isna(),
            "Is_Weekend"
        ].isna().all(),

    "No_Infinite_Predictor_Values":
        finite_values.all(),

    "All_Predictors_Have_Observed_Values":
        X_provisional.notna().any().all(),

    "Model_Training_Disabled":
        MODEL_TRAINING_ENABLED is False
}

engineering_results = pd.DataFrame([
    {
        "Validation_Check": name,
        "Result": "PASS" if passed else "REVIEW"
    }
    for name, passed in engineering_checks.items()
])

print("\nFEATURE ENGINEERING CHECKS")

print(
    engineering_results.to_string(index=False)
)

engineering_passed = int(
    engineering_results["Result"].eq("PASS").sum()
)

engineering_failed = (
    len(engineering_results)
    - engineering_passed
)

print(f"\nEngineering checks passed: {engineering_passed}")
print(f"Engineering checks requiring review: {engineering_failed}")

# --------------------------------------------------
# 11. Identify records requiring further review
# --------------------------------------------------

complete_feature_rows = (
    X_provisional.notna().all(axis=1)
)

timestamp_review = (
    ~features["Pickup_Comparison_Matches"]
    | ~features["Deadline_Comparison_Matches"]
)

review_required = (
    ~complete_feature_rows
    | timestamp_review
)

# This is an audit flag, not a predictor or
# a final operational scoring eligibility decision.

features["Feature_Review_Required"] = (
    review_required
)

engineering_summary = pd.DataFrame([

    {"Metric": "Historical_Records",
     "Value": len(features)},

    {"Metric": "Direct_Features",
     "Value": 4},

    {"Metric": "Engineered_Features",
     "Value": 6},

    {"Metric": "Total_Predictors",
     "Value": X_provisional.shape[1]},

    {"Metric": "Pickup_Parse_Failures",
     "Value": pickup_parse_failures},

    {"Metric": "Promise_Parse_Failures",
     "Value": promise_parse_failures},

    {"Metric": "Pickup_Comparison_Mismatches",
     "Value": pickup_mismatches},

    {"Metric": "Deadline_Comparison_Mismatches",
     "Value": deadline_mismatches},

    {"Metric": "Invalid_Weight_Values",
     "Value": int(invalid_weight.sum())},

    {"Metric": "Invalid_Parcel_Counts",
     "Value": int(invalid_parcels.sum())},

    {"Metric": "Invalid_Promised_Transit_Days",
     "Value": int(invalid_transit.sum())},

    {"Metric": "Negative_Deadline_Hours",
     "Value": negative_deadline_hours},

    {"Metric": "Complete_Feature_Rows",
     "Value": int(complete_feature_rows.sum())},

    {"Metric": "Incomplete_Feature_Rows",
     "Value": int((~complete_feature_rows).sum())},

    {"Metric": "Records_Requiring_Review",
     "Value": int(review_required.sum())},

    {"Metric": "Records_Without_Flagged_Issues",
     "Value": int((~review_required).sum())},

    {"Metric": "Records_Removed",
     "Value": 0},

    {"Metric": "On_Time",
     "Value": int(y_provisional.eq(0).sum())},

    {"Metric": "Late",
     "Value": int(y_provisional.eq(1).sum())}
])

# --------------------------------------------------
# 12. Export aggregate evidence only
# --------------------------------------------------

feature_quality.to_csv(
    REPORTS_DIR / "stage11_feature_quality.csv",
    index=False
)

engineering_results.to_csv(
    REPORTS_DIR / "stage11_feature_engineering_checks.csv",
    index=False
)

engineering_summary.to_csv(
    REPORTS_DIR / "stage11_feature_engineering_summary.csv",
    index=False
)

print("\nFEATURE ENGINEERING SUMMARY")

print(
    engineering_summary.to_string(index=False)
)

if engineering_failed:

    raise ValueError(
        "Feature engineering checks require review. "
        "Do not proceed to dataset partitioning."
    )

print("\nFINAL STATUS - PART C2")
print("Provisional predictors constructed: Yes")
print("Historical records removed: No")
print("Historical target modified: No")
print("Raw data modified: No")
print("Missing values imputed: No")
print("Predictors scaled or encoded: No")
print("Scoring-time availability verified: No")
print("Model trained: No")
print("Formal dataset approval: Pending")




# ==================================================
# PART D1: DETAILED FEATURE QUALITY INVESTIGATION
# ==================================================

print("\n" + "=" * 65)
print("PART D1: FEATURE QUALITY INVESTIGATION")
print("=" * 65)

# --------------------------------------------------
# 1. Identify timestamp issue categories
# --------------------------------------------------

pickup_missing = pickup_original.isna()

pickup_mismatch = (
    pickup_original.notna()
    & ~features["Pickup_Comparison_Matches"]
)

promise_missing = deadline_original.isna()

deadline_mismatch = (
    deadline_original.notna()
    & ~features["Deadline_Comparison_Matches"]
)

negative_hours = hours_until_deadline.lt(0)

incomplete_features = (
    X_provisional.isna().any(axis=1)
)

# --------------------------------------------------
# 2. Construct local audit dataset
# --------------------------------------------------

audit = features[
    [
        "Shipment_ID",
        "Pickup_DateTime_Raw",
        "Pickup_Original_Parsed",
        "Pickup_Corrected",
        "Promised_Delivery_Date_Raw",
        "Deadline_Original_Parsed",
        "Deadline",
        "Actual_Source",
        "Swap_Verified",
        TARGET_COLUMN
    ]
].copy()

audit["Pickup_Parse_Failure"] = pickup_missing
audit["Pickup_Mismatch"] = pickup_mismatch
audit["Promise_Parse_Failure"] = promise_missing
audit["Deadline_Mismatch"] = deadline_mismatch
audit["Negative_Deadline_Hours"] = negative_hours
audit["Incomplete_Features"] = incomplete_features
audit["Feature_Review_Required"] = review_required

audit["Original_Deadline_Hours"] = (
    hours_until_deadline
)

audit["Pickup_Difference_Hours"] = (
    features["Pickup_Corrected"]
    - pickup_original
).dt.total_seconds() / 3600

flagged_audit = audit.loc[
    review_required
].copy()

print("\nFLAGGED SHIPMENT POPULATION")
print(f"Total historical records: {len(audit)}")
print(f"Flagged records: {len(flagged_audit)}")

# --------------------------------------------------
# 3. Investigate overlap between issues
# --------------------------------------------------

issue_columns = [
    "Pickup_Parse_Failure",
    "Pickup_Mismatch",
    "Promise_Parse_Failure",
    "Deadline_Mismatch",
    "Negative_Deadline_Hours",
    "Incomplete_Features"
]

issue_overlap = (
    flagged_audit
    .groupby(issue_columns, dropna=False)
    .agg(
        Shipment_Count=("Shipment_ID", "size"),
        Late_Count=(TARGET_COLUMN, "sum")
    )
    .reset_index()
)

issue_overlap["On_Time_Count"] = (
    issue_overlap["Shipment_Count"]
    - issue_overlap["Late_Count"]
)

print("\nTIMESTAMP ISSUE OVERLAP")
print(issue_overlap.to_string(index=False))

# --------------------------------------------------
# 4. Investigate correction lineage
# --------------------------------------------------

lineage_review = (
    flagged_audit
    .groupby("Actual_Source", dropna=False)
    .agg(
        Shipment_Count=("Shipment_ID", "size"),
        Late_Count=(TARGET_COLUMN, "sum")
    )
    .reset_index()
)

lineage_review["On_Time_Count"] = (
    lineage_review["Shipment_Count"]
    - lineage_review["Late_Count"]
)

print("\nFLAGGED RECORD CORRECTION LINEAGE")
print(lineage_review.to_string(index=False))

# --------------------------------------------------
# 5. Compare flagged and unflagged populations
# --------------------------------------------------

population_records = []

for population_name, mask in [
    ("Requires_Review", review_required),
    ("Without_Flagged_Issues", ~review_required),
    (
        "All_Historical_Records",
        pd.Series(True, index=features.index)
    )
]:

    population = features.loc[mask]

    total = len(population)

    late = int(
        population[TARGET_COLUMN].eq(1).sum()
    )

    on_time = int(
        population[TARGET_COLUMN].eq(0).sum()
    )

    population_records.append({
        "Population": population_name,
        "Total_Records": total,
        "On_Time": on_time,
        "Late": late,
        "Late_Rate_Percent": (
            round(late / total * 100, 4)
            if total else np.nan
        )
    })

population_review = pd.DataFrame(
    population_records
)

print("\nPOPULATION COMPARISON")
print(population_review.to_string(index=False))

# --------------------------------------------------
# 6. Investigate numerical outliers
# --------------------------------------------------
# IQR thresholds are diagnostic only.
# Do not remove, cap or transform any values.

outlier_features = [
    "Weight_kg",
    "Parcel_Count",
    "Weight_Per_Parcel",
    "Promised_Transit_Days",
    "Hours_Until_Deadline"
]

outlier_records = []

for column in outlier_features:

    observed = X_provisional[column].dropna()

    q1 = observed.quantile(0.25)
    q3 = observed.quantile(0.75)

    iqr = q3 - q1

    lower_fence = q1 - 1.5 * iqr
    upper_fence = q3 + 1.5 * iqr

    below = observed.lt(lower_fence)
    above = observed.gt(upper_fence)

    outlier_records.append({

        "Feature": column,
        "Observed_Records": len(observed),
        "Minimum": observed.min(),
        "Q1": q1,
        "Median": observed.median(),
        "Q3": q3,
        "P95": observed.quantile(0.95),
        "P99": observed.quantile(0.99),
        "Maximum": observed.max(),
        "IQR": iqr,
        "Lower_Fence": lower_fence,
        "Upper_Fence": upper_fence,
        "Below_Lower_Fence": int(below.sum()),
        "Above_Upper_Fence": int(above.sum()),
        "Total_IQR_Flags": int(
            (below | above).sum()
        ),
        "IQR_Zero": bool(iqr == 0),
        "Treatment": "Investigate_Only"
    })

outlier_summary = pd.DataFrame(
    outlier_records
)

print("\nNUMERICAL OUTLIER INVESTIGATION")

print(
    outlier_summary[
        [
            "Feature",
            "Median",
            "P99",
            "Maximum",
            "Total_IQR_Flags",
            "IQR_Zero"
        ]
    ].to_string(index=False)
)

# --------------------------------------------------
# 7. Investigate service-level categories
# --------------------------------------------------

service_summary = (
    features
    .groupby("Service_Level", dropna=False)
    .agg(
        Shipment_Count=("Shipment_ID", "size"),
        Median_Weight_kg=("Weight_kg", "median"),
        Maximum_Weight_kg=("Weight_kg", "max"),
        Median_Parcel_Count=("Parcel_Count", "median"),
        Maximum_Parcel_Count=("Parcel_Count", "max"),
        Maximum_Weight_Per_Parcel=(
            "Weight_Per_Parcel", "max"
        )
    )
    .reset_index()
)

service_summary["Population_Percentage"] = (
    service_summary["Shipment_Count"]
    / len(features) * 100
).round(4)

print("\nSERVICE LEVEL INVESTIGATION")
print(service_summary.to_string(index=False))

# --------------------------------------------------
# 8. Validate investigation results
# --------------------------------------------------

investigation_checks = {

    "Historical_Population_Preserved":
        len(features) == 8646,

    "Flagged_Population_20":
        len(flagged_audit) == 20,

    "Unflagged_Population_8626":
        int((~review_required).sum()) == 8626,

    "Pickup_Parse_Failures_8":
        int(pickup_missing.sum()) == 8,

    "Pickup_Mismatches_12":
        int(pickup_mismatch.sum()) == 12,

    "Negative_Deadline_Hours_5":
        int(negative_hours.sum()) == 5,

    "Incomplete_Feature_Rows_13":
        int(incomplete_features.sum()) == 13,

    "Issue_Overlap_Reconciles":
        issue_overlap["Shipment_Count"].sum()
        == len(flagged_audit),

    "Correction_Lineage_Reconciles":
        lineage_review["Shipment_Count"].sum()
        == len(flagged_audit),

    "Service_Level_Counts_Reconcile":
        service_summary["Shipment_Count"].sum()
        == len(features),

    "Target_Distribution_Preserved":
        (
            features[TARGET_COLUMN].eq(0).sum() == 7097
            and
            features[TARGET_COLUMN].eq(1).sum() == 1549
        ),

    "Predictor_Matrix_Unchanged":
        X_provisional.equals(
            features[BASELINE_FEATURES]
        ),

    "Model_Training_Disabled":
        MODEL_TRAINING_ENABLED is False
}

investigation_results = pd.DataFrame([
    {
        "Validation_Check": name,
        "Result": "PASS" if passed else "REVIEW"
    }
    for name, passed in investigation_checks.items()
])

print("\nFEATURE INVESTIGATION CHECKS")
print(investigation_results.to_string(index=False))

investigation_passed = int(
    investigation_results["Result"].eq("PASS").sum()
)

investigation_failed = (
    len(investigation_results)
    - investigation_passed
)

print(f"\nInvestigation checks passed: {investigation_passed}")
print(f"Investigation checks requiring review: {investigation_failed}")

# --------------------------------------------------
# 9. Export aggregate investigation reports
# --------------------------------------------------

aggregate_reports = {

    "stage11_issue_overlap.csv":
        issue_overlap,

    "stage11_flagged_lineage_summary.csv":
        lineage_review,

    "stage11_population_comparison.csv":
        population_review,

    "stage11_outlier_investigation.csv":
        outlier_summary,

    "stage11_service_level_investigation.csv":
        service_summary,

    "stage11_feature_investigation_checks.csv":
        investigation_results
}

for filename, dataframe in aggregate_reports.items():

    dataframe.to_csv(
        REPORTS_DIR / filename,
        index=False
    )

    print(f"Saved: {filename}")

if investigation_failed:

    raise ValueError(
        "Feature investigation requires review."
    )

# --------------------------------------------------
# 10. Save record-level audit locally
# --------------------------------------------------
# Do not commit or publicly share this file.

audit_path = (
    PROCESSED_DIR
    / "stage11_flagged_shipment_audit.csv"
)

flagged_audit.to_csv(
    audit_path,
    index=False
)

print(f"\nLocal audit saved: {audit_path.name}")

print("\nFINAL STATUS - PART D1")
print("Feature investigation completed: Yes")
print("Records requiring review: 20")
print("Records removed: No")
print("Outliers removed or capped: No")
print("Missing values imputed: No")
print("Historical target modified: No")
print("Raw data modified: No")
print("Scoring-time availability verified: No")
print("Model trained: No")
print("Formal dataset approval: Pending")


# ==================================================
# PART D2: SCORING-TIME AVAILABILITY AND LEAKAGE
# ==================================================

print("\n" + "=" * 65)
print("PART D2: SCORING-TIME AND LEAKAGE VALIDATION")
print("=" * 65)

# Preserve the existing provisional matrix.

X_before_d2 = X_provisional.copy(deep=True)
y_before_d2 = y_provisional.copy(deep=True)

# --------------------------------------------------
# 1. Standardize service-level categories
# --------------------------------------------------

features["Service_Level_Original"] = (
    features["Service_Level"].copy()
)

service_mapping = {
    "economy": "Economy",
    "express": "Express",
    "standard": "Standard"
}

normalized_service = (
    features["Service_Level_Original"]
    .astype("string")
    .str.strip()
    .str.casefold()
)

standardized_service = (
    normalized_service
    .map(service_mapping)
    .astype("string")
)

unknown_service = (
    normalized_service.notna()
    & standardized_service.isna()
)

if unknown_service.any():

    raise ValueError(
        "Unknown service-level categories require review."
    )

features["Service_Level"] = standardized_service

service_changed = (
    features["Service_Level_Original"]
    .ne(features["Service_Level"])
    .fillna(False)
)

service_standardization = (
    features
    .groupby(
        ["Service_Level_Original", "Service_Level"],
        dropna=False
    )
    .size()
    .reset_index(name="Shipment_Count")
)

print("\nSERVICE LEVEL STANDARDIZATION")

print(
    service_standardization.to_string(index=False)
)

print(
    f"Values standardized: {int(service_changed.sum())}"
)

print("\nSTANDARDIZED SERVICE LEVEL COUNTS")

print(
    features["Service_Level"]
    .value_counts(dropna=False)
    .to_string()
)

# --------------------------------------------------
# 2. Rebuild the provisional predictor matrix
# --------------------------------------------------

X_provisional = features[
    BASELINE_FEATURES
].copy()

y_provisional = features[
    TARGET_COLUMN
].copy()

# No target-based transformation.
# No imputation, scaling, encoding or model fitting.

# --------------------------------------------------
# 3. Document feature provenance
# --------------------------------------------------

feature_sources = {

    "Service_Level":
        "Original shipment service level",

    "Weight_kg":
        "Original shipment weight",

    "Parcel_Count":
        "Original shipment parcel count",

    "Promised_Transit_Days":
        "Original promised transit duration",

    "Pickup_Hour":
        "Pickup_Original_Parsed",

    "Pickup_DayOfWeek":
        "Pickup_Original_Parsed",

    "Pickup_Month":
        "Pickup_Original_Parsed",

    "Is_Weekend":
        "Pickup_Original_Parsed",

    "Weight_Per_Parcel":
        "Original Weight_kg and Parcel_Count",

    "Hours_Until_Deadline":
        "Original pickup and original promised deadline"
}

availability_records = []

for column in BASELINE_FEATURES:

    availability_records.append({

        "Feature": column,

        "Source": feature_sources[column],

        "Scoring_Point": "Pickup",

        "Expected_Availability":
            "At_Pickup_Conditional",

        "Historical_Availability_Verified": "No",

        "Post_Outcome_Information_Required": "No",

        "Missing_Values": int(
            X_provisional[column].isna().sum()
        ),

        "Approval_Status": "Pending",

        "Use_In_Model_Now": "No",

        "Required_Evidence":
            "Confirm original value and availability "
            "at historical scoring point"
    })

availability_register = pd.DataFrame(
    availability_records
)

# --------------------------------------------------
# 4. Independently reconstruct engineered features
# --------------------------------------------------
# Use original parsed inputs only.
# Do not use corrected outcome-related timestamps.

expected_hour = (
    pickup_original.dt.hour.astype("Int64")
)

expected_day = (
    pickup_original.dt.dayofweek.astype("Int64")
)

expected_month = (
    pickup_original.dt.month.astype("Int64")
)

expected_weekend = (
    expected_day.ge(5).astype("Int64")
)

expected_weight_per_parcel = (
    features["Weight_kg"]
    / features["Parcel_Count"]
).where(
    features["Weight_kg"].notna()
    & features["Parcel_Count"].gt(0)
)

expected_weight_per_parcel = (
    expected_weight_per_parcel
    .replace([np.inf, -np.inf], np.nan)
)

expected_deadline_hours = (
    deadline_original - pickup_original
).dt.total_seconds() / 3600

expected_deadline_hours = (
    expected_deadline_hours.where(
        expected_deadline_hours.ge(0)
    )
)

def numeric_values_match(left, right):

    return bool(
        np.allclose(
            left.to_numpy(
                dtype=float,
                na_value=np.nan
            ),
            right.to_numpy(
                dtype=float,
                na_value=np.nan
            ),
            equal_nan=True
        )
    )

# --------------------------------------------------
# 5. Verify predictor exclusion rules
# --------------------------------------------------

restricted_columns = {

    "Shipment_ID",
    "Late_Delivery",
    "Delivery_DateTime",
    "Delivery_Status",
    "Actual_Corrected",
    "Actual_Source",
    "Swap_Verified",
    "OTD_Eligible",
    "Pickup_Corrected",
    "Deadline",
    "Previous_Eligible_Reconstructed",
    "Feature_Review_Required",
    "Pickup_Comparison_Matches",
    "Deadline_Comparison_Matches",
    "Pickup_Difference_Hours",
    "Delay_Reason",
    "Hours_Late_Recorded",
    "Event_DateTime",
    "Actual_Avg_Headcount",
    "Overtime_Hours",
    "Load_Batch_ID",
    "Service_Level_Original"
}

restricted_overlap = (
    set(X_provisional.columns)
    & restricted_columns
)

# --------------------------------------------------
# 6. Validate structural leakage controls
# --------------------------------------------------

leakage_checks = {

    "Historical_Population_Preserved":
        len(X_provisional) == 8646,

    "Exact_Ten_Feature_Allowlist":
        X_provisional.columns.tolist()
        == BASELINE_FEATURES,

    "No_Restricted_Predictors":
        len(restricted_overlap) == 0,

    "Target_Excluded_From_Predictors":
        TARGET_COLUMN not in X_provisional.columns,

    "Target_Values_Unchanged":
        y_provisional.equals(y_before_d2),

    "Predictor_Target_Alignment":
        X_provisional.index.equals(
            y_provisional.index
        ),

    "Three_Service_Level_Categories":
        set(
            X_provisional["Service_Level"]
            .dropna().unique()
        ) == {"Economy", "Express", "Standard"},

    "Service_Level_Counts_Reconcile":
        (
            X_provisional["Service_Level"]
            .value_counts().to_dict()
            == {
                "Economy": 1725,
                "Express": 1592,
                "Standard": 5329
            }
        ),

    "Service_Standardization_88_Records":
        int(service_changed.sum()) == 88,

    "Original_Service_Values_Preserved":
        features["Service_Level_Original"].equals(
            X_before_d2["Service_Level"]
        ),

    "Other_Nine_Predictors_Unchanged":
        X_provisional.drop(
            columns="Service_Level"
        ).equals(
            X_before_d2.drop(
                columns="Service_Level"
            )
        ),

    "Pickup_Hour_Uses_Original_Input":
        X_provisional["Pickup_Hour"].equals(
            expected_hour
        ),

    "Pickup_Day_Uses_Original_Input":
        X_provisional["Pickup_DayOfWeek"].equals(
            expected_day
        ),

    "Pickup_Month_Uses_Original_Input":
        X_provisional["Pickup_Month"].equals(
            expected_month
        ),

    "Weekend_Uses_Original_Input":
        X_provisional["Is_Weekend"].equals(
            expected_weekend
        ),

    "Weight_Per_Parcel_Formula_Valid":
        numeric_values_match(
            X_provisional["Weight_Per_Parcel"],
            expected_weight_per_parcel
        ),

    "Deadline_Hours_Uses_Original_Inputs":
        numeric_values_match(
            X_provisional["Hours_Until_Deadline"],
            expected_deadline_hours
        ),

    "Ambiguous_Pickup_Not_Backfilled":
        X_provisional.loc[
            pickup_original.isna(),
            [
                "Pickup_Hour",
                "Pickup_DayOfWeek",
                "Pickup_Month",
                "Is_Weekend",
                "Hours_Until_Deadline"
            ]
        ].isna().all().all(),

    "Incomplete_Feature_Rows_Preserved":
        int(
            X_provisional.isna().any(axis=1).sum()
        ) == 13,

    "Flagged_Records_Retained":
        int(review_required.sum()) == 20,

    "All_Features_Pending_Approval":
        availability_register[
            "Approval_Status"
        ].eq("Pending").all(),

    "No_Features_Authorized_For_Fitting":
        availability_register[
            "Use_In_Model_Now"
        ].eq("No").all(),

    "Model_Training_Disabled":
        MODEL_TRAINING_ENABLED is False
}

leakage_results = pd.DataFrame([

    {
        "Validation_Check": name,
        "Result": "PASS" if passed else "REVIEW"
    }

    for name, passed in leakage_checks.items()
])

print("\nSTRUCTURAL LEAKAGE VALIDATION CHECKS")

print(
    leakage_results.to_string(index=False)
)

leakage_passed = int(
    leakage_results["Result"].eq("PASS").sum()
)

leakage_failed = (
    len(leakage_results) - leakage_passed
)

print(f"\nLeakage checks passed: {leakage_passed}")
print(f"Leakage checks requiring review: {leakage_failed}")

# --------------------------------------------------
# 7. Document outstanding governance dependencies
# --------------------------------------------------

governance_register = pd.DataFrame([

    {
        "Dependency":
            "Historical scoring-time availability",
        "Status": "Pending",
        "Required_Action":
            "Confirm source values were available "
            "and unchanged at pickup"
    },

    {
        "Dependency":
            "Original pickup timestamp exceptions",
        "Status": "Pending",
        "Required_Action":
            "Resolve 20 flagged records using "
            "permitted scoring-time evidence"
    },

    {
        "Dependency":
            "Numerical outliers and weight units",
        "Status": "Pending",
        "Required_Action":
            "Confirm business-valid ranges and units"
    },

    {
        "Dependency":
            "Service-level standardization",
        "Status": "Provisional",
        "Required_Action":
            "Confirm three canonical service categories"
    },

    {
        "Dependency":
            "Timezone and DST validation",
        "Status": "Pending",
        "Required_Action":
            "Retain approved prototype common clock "
            "until source timezone evidence is available"
    },

    {
        "Dependency":
            "Chronological label availability",
        "Status": "Pending",
        "Required_Action":
            "Verify training labels were observable "
            "before subsequent evaluation periods"
    },

    {
        "Dependency":
            "Authoritative cleaned dataset",
        "Status": "Pending",
        "Required_Action":
            "Reconcile against approved DA dataset"
    },

    {
        "Dependency":
            "Completed-shipment selection bias",
        "Status": "Pending",
        "Required_Action":
            "Assess representativeness for operational "
            "pickup-time scoring population"
    },

    {
        "Dependency":
            "Formal model fitting approval",
        "Status": "Pending",
        "Required_Action":
            "Obtain required dataset and feature approvals"
    }
])

# --------------------------------------------------
# 8. Export aggregate evidence
# --------------------------------------------------

d2_reports = {

    "stage11_service_level_standardization.csv":
        service_standardization,

    "stage11_scoring_time_availability.csv":
        availability_register,

    "stage11_leakage_validation_checks.csv":
        leakage_results,

    "stage11_governance_dependencies.csv":
        governance_register
}

for filename, dataframe in d2_reports.items():

    dataframe.to_csv(
        REPORTS_DIR / filename,
        index=False
    )

    print(f"Saved: {filename}")

if leakage_failed:

    raise ValueError(
        "Structural leakage checks require review. "
        "Do not proceed to dataset partitioning."
    )

print("\nFINAL STATUS - PART D2")

print("Historical records retained: 8646")
print("Provisional predictors: 10")
print("Service-level categories standardized: Yes")
print("Structural leakage checks passed: Yes")
print("Outcome information used as predictors: No")
print("Flagged shipments removed: No")
print("Outliers removed or capped: No")
print("Missing values imputed: No")
print("Historical target modified: No")
print("Raw data modified: No")
print("Scoring-time availability verified: No")
print("Model trained: No")
print("Formal dataset approval: Pending")



# ==================================================
# PART E: PREDICTOR, TARGET AND METADATA SEPARATION
# ==================================================

print("\n" + "=" * 65)
print("PART E: DATASET SEPARATION")
print("=" * 65)

# --------------------------------------------------
# 1. Create separate predictor and target datasets
# --------------------------------------------------

X_final_provisional = (
    X_provisional.copy(deep=True)
    .reset_index(drop=True)
)

y_final_provisional = (
    y_provisional.copy(deep=True)
    .to_frame(name=TARGET_COLUMN)
    .reset_index(drop=True)
)

# --------------------------------------------------
# 2. Define audit metadata fields
# --------------------------------------------------

metadata_columns = [

    "Shipment_ID",

    "Pickup_DateTime_Raw",
    "Pickup_Original_Parsed",
    "Pickup_Corrected",

    "Promised_Delivery_Date_Raw",
    "Deadline_Original_Parsed",
    "Deadline",

    "Actual_Corrected",
    "Actual_Source",
    "Swap_Verified",

    "Service_Level_Original",

    "Pickup_Comparison_Matches",
    "Deadline_Comparison_Matches",

    "Feature_Review_Required"
]

missing_metadata_columns = (
    set(metadata_columns)
    - set(features.columns)
)

if missing_metadata_columns:

    raise ValueError(
        f"Missing metadata columns: "
        f"{missing_metadata_columns}"
    )

metadata = (
    features[metadata_columns]
    .copy(deep=True)
    .reset_index(drop=True)
)

# --------------------------------------------------
# 3. Establish a stable dataset row identifier
# --------------------------------------------------

metadata.insert(
    0,
    "Dataset_Row_ID",
    np.arange(1, len(metadata) + 1)
)

# Dataset_Row_ID is audit metadata only.
# It must never become a predictor.

# --------------------------------------------------
# 4. Preserve feature quality indicators
# --------------------------------------------------

metadata["Incomplete_Features"] = (
    X_final_provisional
    .isna()
    .any(axis=1)
)

metadata["Missing_Predictor_Count"] = (
    X_final_provisional
    .isna()
    .sum(axis=1)
)

metadata["Feature_Approval_Status"] = "Pending"

metadata["Dataset_Status"] = "Provisional"

metadata["Model_Fitting_Authorized"] = False

# --------------------------------------------------
# 5. Preserve temporal audit information
# --------------------------------------------------

metadata["Historical_Pickup_Reference"] = (
    pd.to_datetime(
        metadata["Pickup_Corrected"],
        errors="raise"
    )
)

metadata["Original_Scoring_Time_Candidate"] = (
    pd.to_datetime(
        metadata["Pickup_Original_Parsed"],
        errors="raise"
    )
)

metadata["Outcome_Event_Time"] = (
    pd.to_datetime(
        metadata["Actual_Corrected"],
        errors="raise"
    )
)

# The outcome event timestamp is NOT necessarily
# the time at which the label became available.
# Recording, ingestion and correction delays
# have not yet been established.

metadata["Verified_Label_Available_At"] = pd.NaT

metadata["Label_Availability_Verified"] = False

metadata["Scoring_Time_Availability_Verified"] = False

# --------------------------------------------------
# 6. Identify historical feature review populations
# --------------------------------------------------

metadata["Historical_Review_Group"] = np.where(

    metadata["Feature_Review_Required"],

    "Requires_Review",

    "Without_Flagged_Issues"
)

# Review groups are retrospective audit information.
# They are not predictors or final exclusion rules.

# --------------------------------------------------
# 7. Display dataset dimensions
# --------------------------------------------------

print("\nPROVISIONAL DATASET DIMENSIONS")

print(
    f"Predictor dataset X: "
    f"{X_final_provisional.shape}"
)

print(
    f"Target dataset y: "
    f"{y_final_provisional.shape}"
)

print(
    f"Audit metadata: "
    f"{metadata.shape}"
)

print("\nPREDICTOR COLUMNS")

for column in X_final_provisional.columns:

    print(f" - {column}")

print("\nTARGET DISTRIBUTION")

print(
    y_final_provisional[TARGET_COLUMN]
    .value_counts()
    .sort_index()
    .to_string()
)

# --------------------------------------------------
# 8. Validate dataset separation
# --------------------------------------------------

separation_checks = {

    "Predictor_Rows_8646":
        len(X_final_provisional) == 8646,

    "Target_Rows_8646":
        len(y_final_provisional) == 8646,

    "Metadata_Rows_8646":
        len(metadata) == 8646,

    "Exactly_Ten_Predictors":
        X_final_provisional.shape[1] == 10,

    "Exact_Approved_Candidate_Allowlist":
        X_final_provisional.columns.tolist()
        == BASELINE_FEATURES,

    "Exactly_One_Target_Column":
        y_final_provisional.columns.tolist()
        == [TARGET_COLUMN],

    "Predictor_Values_Unchanged":
        X_final_provisional.equals(
            X_provisional.reset_index(drop=True)
        ),

    "Target_Values_Unchanged":
        y_final_provisional[TARGET_COLUMN].equals(
            y_provisional.reset_index(drop=True)
        ),

    "All_Dataset_Indexes_Aligned":
        (
            X_final_provisional.index.equals(
                y_final_provisional.index
            )
            and
            X_final_provisional.index.equals(
                metadata.index
            )
        ),

    "Shipment_Order_Preserved":
        metadata["Shipment_ID"].equals(
            features["Shipment_ID"]
            .reset_index(drop=True)
        ),

    "Unique_Shipment_IDs":
        metadata["Shipment_ID"].is_unique,

    "No_Missing_Shipment_IDs":
        metadata["Shipment_ID"].notna().all(),

    "Unique_Dataset_Row_IDs":
        metadata["Dataset_Row_ID"].is_unique,

    "Sequential_Dataset_Row_IDs":
        np.array_equal(
            metadata["Dataset_Row_ID"].to_numpy(),
            np.arange(1, 8647)
        ),

    "No_Target_In_Predictors":
        TARGET_COLUMN not in
        X_final_provisional.columns,

    "No_Restricted_Predictors":
        not bool(
            restricted_columns
            & set(X_final_provisional.columns)
        ),

    "No_Metadata_In_Predictors":
        not bool(
            set(metadata.columns)
            & set(X_final_provisional.columns)
        ),

    "On_Time_Count_7097":
        y_final_provisional[TARGET_COLUMN]
        .eq(0).sum() == 7097,

    "Late_Count_1549":
        y_final_provisional[TARGET_COLUMN]
        .eq(1).sum() == 1549,

    "Incomplete_Feature_Rows_13":
        metadata["Incomplete_Features"]
        .sum() == 13,

    "Flagged_Shipments_20":
        metadata["Feature_Review_Required"]
        .sum() == 20,

    "Unflagged_Shipments_8626":
        (~metadata["Feature_Review_Required"])
        .sum() == 8626,

    "Historical_Pickup_Reference_Complete":
        metadata["Historical_Pickup_Reference"]
        .notna().all(),

    "Outcome_Event_Time_Complete":
        metadata["Outcome_Event_Time"]
        .notna().all(),

    "Unverified_Label_Availability_Not_Invented":
        metadata["Verified_Label_Available_At"]
        .isna().all(),

    "No_Model_Fitting_Authorization":
        (~metadata["Model_Fitting_Authorized"])
        .all(),

    "Model_Training_Disabled":
        MODEL_TRAINING_ENABLED is False
}

separation_results = pd.DataFrame([

    {
        "Validation_Check": name,
        "Result": "PASS" if passed else "REVIEW"
    }

    for name, passed in separation_checks.items()
])

print("\nDATASET SEPARATION CHECKS")

print(
    separation_results.to_string(index=False)
)

separation_passed = int(
    separation_results["Result"]
    .eq("PASS").sum()
)

separation_failed = (
    len(separation_results)
    - separation_passed
)

print(
    f"\nSeparation checks passed: "
    f"{separation_passed}"
)

print(
    f"Separation checks requiring review: "
    f"{separation_failed}"
)

# --------------------------------------------------
# 9. Generate dataset separation summary
# --------------------------------------------------

separation_summary = pd.DataFrame([

    {"Metric": "Predictor_Rows",
     "Value": len(X_final_provisional)},

    {"Metric": "Predictor_Columns",
     "Value": X_final_provisional.shape[1]},

    {"Metric": "Target_Rows",
     "Value": len(y_final_provisional)},

    {"Metric": "Target_Columns",
     "Value": y_final_provisional.shape[1]},

    {"Metric": "Metadata_Rows",
     "Value": len(metadata)},

    {"Metric": "Metadata_Columns",
     "Value": metadata.shape[1]},

    {"Metric": "Unique_Shipment_IDs",
     "Value": metadata["Shipment_ID"].nunique()},

    {"Metric": "On_Time",
     "Value": int(
         y_final_provisional[TARGET_COLUMN]
         .eq(0).sum()
     )},

    {"Metric": "Late",
     "Value": int(
         y_final_provisional[TARGET_COLUMN]
         .eq(1).sum()
     )},

    {"Metric": "Incomplete_Feature_Rows",
     "Value": int(
         metadata["Incomplete_Features"].sum()
     )},

    {"Metric": "Flagged_Shipments",
     "Value": int(
         metadata["Feature_Review_Required"].sum()
     )},

    {"Metric": "Unflagged_Shipments",
     "Value": int(
         (~metadata["Feature_Review_Required"])
         .sum()
     )},

    {"Metric": "Verified_Label_Availability_Records",
     "Value": int(
         metadata["Label_Availability_Verified"]
         .sum()
     )},

    {"Metric": "Records_Removed",
     "Value": 0},

    {"Metric": "Records_Authorized_For_Model_Fitting",
     "Value": int(
         metadata["Model_Fitting_Authorized"]
         .sum()
     )}
])

# --------------------------------------------------
# 10. Export aggregate validation reports
# --------------------------------------------------

separation_results.to_csv(

    REPORTS_DIR
    / "stage11_dataset_separation_checks.csv",

    index=False
)

separation_summary.to_csv(

    REPORTS_DIR
    / "stage11_dataset_separation_summary.csv",

    index=False
)

print("\nDATASET SEPARATION SUMMARY")

print(
    separation_summary.to_string(index=False)
)

if separation_failed:

    raise ValueError(
        "Dataset separation requires review. "
        "Do not proceed to partitioning."
    )

# --------------------------------------------------
# 11. Final status
# --------------------------------------------------

print("\nFINAL STATUS - PART E")

print("Predictors separated: Yes")
print("Target separated: Yes")
print("Audit metadata separated: Yes")
print("Row alignment preserved: Yes")
print("Historical records removed: No")
print("Missing values imputed: No")
print("Numerical outliers removed: No")
print("Historical target modified: No")
print("Chronological partitions created: No")
print("Record-level datasets exported: No")
print("Label availability verified: No")
print("Scoring-time availability verified: No")
print("Model trained: No")
print("Formal dataset approval: Pending")


# ==================================================
# PART F: PROVISIONAL CHRONOLOGICAL PARTITIONING
# ==================================================

print("\n" + "=" * 65)
print("PART F: CHRONOLOGICAL PARTITIONING")
print("=" * 65)

# --------------------------------------------------
# 1. Define proposed partition proportions
# --------------------------------------------------

TRAIN_RATIO = 0.70
VALIDATION_RATIO = 0.15
TEST_RATIO = 0.15

assert np.isclose(
    TRAIN_RATIO + VALIDATION_RATIO + TEST_RATIO,
    1.0
)

total_records = len(metadata)

# --------------------------------------------------
# 2. Create chronological audit reference
# --------------------------------------------------
# Corrected pickup timestamps are used for
# retrospective partition planning only.
# They are not introduced into the predictors.

chronology = metadata[
    [
        "Dataset_Row_ID",
        "Shipment_ID",
        "Historical_Pickup_Reference",
        "Original_Scoring_Time_Candidate",
        "Outcome_Event_Time",
        "Verified_Label_Available_At",
        "Label_Availability_Verified",
        "Feature_Review_Required",
        "Incomplete_Features"
    ]
].copy()

chronology[TARGET_COLUMN] = (
    y_final_provisional[TARGET_COLUMN]
)

chronology = chronology.sort_values(
    [
        "Historical_Pickup_Reference",
        "Dataset_Row_ID"
    ]
).reset_index(drop=True)

assert chronology[
    "Historical_Pickup_Reference"
].notna().all()

# --------------------------------------------------
# 3. Determine chronological boundaries
# --------------------------------------------------

train_position = int(
    total_records * TRAIN_RATIO
)

validation_position = int(
    total_records
    * (TRAIN_RATIO + VALIDATION_RATIO)
)

# Keep shipments with identical pickup timestamps
# together rather than splitting timestamp ties.

validation_start = chronology.loc[
    train_position,
    "Historical_Pickup_Reference"
]

test_start = chronology.loc[
    validation_position,
    "Historical_Pickup_Reference"
]

assert validation_start < test_start

print("\nPROPOSED TEMPORAL BOUNDARIES")
print(f"Validation starts: {validation_start}")
print(f"Testing starts: {test_start}")

# --------------------------------------------------
# 4. Assign provisional chronological partitions
# --------------------------------------------------

pickup_reference = chronology[
    "Historical_Pickup_Reference"
]

chronology["Partition"] = np.select(
    [
        pickup_reference.lt(validation_start),
        pickup_reference.lt(test_start)
    ],
    [
        "Train",
        "Validation"
    ],
    default="Test"
)

# --------------------------------------------------
# 5. Establish outcome observation boundaries
# --------------------------------------------------

observation_cutoff = pd.Timestamp(
    "2026-09-30 23:59:59"
)

chronology["Next_Period_Boundary"] = pd.NaT

chronology.loc[
    chronology["Partition"].eq("Train"),
    "Next_Period_Boundary"
] = validation_start

chronology.loc[
    chronology["Partition"].eq("Validation"),
    "Next_Period_Boundary"
] = test_start

chronology.loc[
    chronology["Partition"].eq("Test"),
    "Next_Period_Boundary"
] = observation_cutoff

# --------------------------------------------------
# 6. Identify known outcome boundary conflicts
# --------------------------------------------------
# Training and validation outcomes must occur
# strictly before the next evaluation period.
# Test outcomes must occur by the observation cutoff.

earlier_partition = chronology[
    "Partition"
].isin(["Train", "Validation"])

chronology["Outcome_Boundary_Conflict"] = (
    (
        earlier_partition
        & chronology["Outcome_Event_Time"].ge(
            chronology["Next_Period_Boundary"]
        )
    )
    |
    (
        chronology["Partition"].eq("Test")
        & chronology["Outcome_Event_Time"].gt(
            observation_cutoff
        )
    )
)

# An event occurring before a boundary does not
# establish that its label was available then.

chronology["Label_Availability_Pending"] = (
    ~chronology["Label_Availability_Verified"]
    | chronology[
        "Verified_Label_Available_At"
    ].isna()
)

# --------------------------------------------------
# 7. Compare original scoring-time allocation
# --------------------------------------------------

original_pickup = chronology[
    "Original_Scoring_Time_Candidate"
]

chronology["Original_Time_Partition"] = np.select(
    [
        original_pickup.isna(),
        original_pickup.lt(validation_start),
        original_pickup.lt(test_start)
    ],
    [
        "Unresolved",
        "Train",
        "Validation"
    ],
    default="Test"
)

chronology["Partition_Assignment_Review"] = (
    chronology["Original_Time_Partition"]
    .ne(chronology["Partition"])
)

# These are retrospective audit indicators.
# They are not predictors or final exclusion rules.

chronology["Model_Fitting_Authorized"] = False

# --------------------------------------------------
# 8. Map partition assignments back to metadata
# --------------------------------------------------

partition_metadata_columns = [
    "Dataset_Row_ID",
    "Partition",
    "Next_Period_Boundary",
    "Outcome_Boundary_Conflict",
    "Label_Availability_Pending",
    "Original_Time_Partition",
    "Partition_Assignment_Review"
]

metadata_partitioned = metadata.merge(
    chronology[partition_metadata_columns],
    on="Dataset_Row_ID",
    how="left",
    validate="one_to_one",
    sort=False
)

# --------------------------------------------------
# 9. Generate aggregate partition summary
# --------------------------------------------------

partition_records = []

for partition_name in [
    "Train",
    "Validation",
    "Test"
]:

    subset = chronology.loc[
        chronology["Partition"].eq(partition_name)
    ]

    count = len(subset)

    late = int(
        subset[TARGET_COLUMN].eq(1).sum()
    )

    on_time = int(
        subset[TARGET_COLUMN].eq(0).sum()
    )

    partition_records.append({

        "Partition": partition_name,

        "Records": count,

        "Population_Percentage": round(
            count / total_records * 100, 4
        ),

        "Earliest_Pickup":
            subset[
                "Historical_Pickup_Reference"
            ].min(),

        "Latest_Pickup":
            subset[
                "Historical_Pickup_Reference"
            ].max(),

        "Latest_Outcome":
            subset["Outcome_Event_Time"].max(),

        "On_Time": on_time,

        "Late": late,

        "Late_Rate_Percent": (
            round(late / count * 100, 4)
            if count else np.nan
        ),

        "Flagged_Shipments": int(
            subset["Feature_Review_Required"].sum()
        ),

        "Incomplete_Feature_Rows": int(
            subset["Incomplete_Features"].sum()
        ),

        "Outcome_Boundary_Conflicts": int(
            subset["Outcome_Boundary_Conflict"].sum()
        ),

        "Partition_Assignment_Review": int(
            subset["Partition_Assignment_Review"].sum()
        ),

        "Label_Availability_Pending": int(
            subset["Label_Availability_Pending"].sum()
        ),

        "Authorized_For_Fitting": 0
    })

partition_summary = pd.DataFrame(
    partition_records
)

print("\nCHRONOLOGICAL PARTITION SUMMARY")

print(
    partition_summary[
        [
            "Partition",
            "Records",
            "Population_Percentage",
            "On_Time",
            "Late",
            "Late_Rate_Percent"
        ]
    ].to_string(index=False)
)

print("\nTEMPORAL GOVERNANCE REVIEW")

print(
    partition_summary[
        [
            "Partition",
            "Outcome_Boundary_Conflicts",
            "Partition_Assignment_Review",
            "Label_Availability_Pending"
        ]
    ].to_string(index=False)
)

# --------------------------------------------------
# 10. Prepare partition datasets in memory
# --------------------------------------------------

partition_datasets = {}

for partition_name in [
    "Train",
    "Validation",
    "Test"
]:

    mask = metadata_partitioned[
        "Partition"
    ].eq(partition_name)

    partition_datasets[partition_name] = {

        "X": X_final_provisional.loc[
            mask
        ].copy(),

        "y": y_final_provisional.loc[
            mask
        ].copy(),

        "Metadata": metadata_partitioned.loc[
            mask
        ].copy()
    }

# --------------------------------------------------
# 11. Validate chronological partitioning
# --------------------------------------------------

train_meta = partition_datasets[
    "Train"
]["Metadata"]

validation_meta = partition_datasets[
    "Validation"
]["Metadata"]

test_meta = partition_datasets[
    "Test"
]["Metadata"]

train_ids = set(train_meta["Shipment_ID"])
validation_ids = set(validation_meta["Shipment_ID"])
test_ids = set(test_meta["Shipment_ID"])

partition_alignment = all(

    datasets["X"].index.equals(
        datasets["y"].index
    )

    and datasets["X"].index.equals(
        datasets["Metadata"].index
    )

    for datasets in partition_datasets.values()
)

partition_allowlist_valid = all(

    datasets["X"].columns.tolist()
    == BASELINE_FEATURES

    for datasets in partition_datasets.values()
)

partition_checks = {

    "Historical_Population_8646":
        len(chronology) == 8646,

    "Three_Nonempty_Partitions":
        set(chronology["Partition"].unique())
        == {"Train", "Validation", "Test"},

    "Partition_Counts_Reconcile":
        partition_summary["Records"].sum() == 8646,

    "No_Train_Validation_Overlap":
        train_ids.isdisjoint(validation_ids),

    "No_Train_Test_Overlap":
        train_ids.isdisjoint(test_ids),

    "No_Validation_Test_Overlap":
        validation_ids.isdisjoint(test_ids),

    "All_Shipment_IDs_Preserved":
        (
            train_ids | validation_ids | test_ids
        ) == set(metadata["Shipment_ID"]),

    "Train_Precedes_Validation":
        train_meta[
            "Historical_Pickup_Reference"
        ].max()
        <
        validation_meta[
            "Historical_Pickup_Reference"
        ].min(),

    "Validation_Precedes_Test":
        validation_meta[
            "Historical_Pickup_Reference"
        ].max()
        <
        test_meta[
            "Historical_Pickup_Reference"
        ].min(),

    "Metadata_Order_Preserved":
        metadata_partitioned[
            "Dataset_Row_ID"
        ].equals(metadata["Dataset_Row_ID"]),

    "Partition_Row_Alignment":
        partition_alignment,

    "Partition_Allowlist_Preserved":
        partition_allowlist_valid,

    "On_Time_Count_7097":
        partition_summary["On_Time"].sum() == 7097,

    "Late_Count_1549":
        partition_summary["Late"].sum() == 1549,

    "Flagged_Shipments_20":
        partition_summary[
            "Flagged_Shipments"
        ].sum() == 20,

    "Incomplete_Feature_Rows_13":
        partition_summary[
            "Incomplete_Feature_Rows"
        ].sum() == 13,

    "Outcome_Conflicts_Accounted_For":
        partition_summary[
            "Outcome_Boundary_Conflicts"
        ].sum()
        ==
        chronology[
            "Outcome_Boundary_Conflict"
        ].sum(),

    "Assignment_Reviews_Accounted_For":
        partition_summary[
            "Partition_Assignment_Review"
        ].sum()
        ==
        chronology[
            "Partition_Assignment_Review"
        ].sum(),

    "Label_Availability_Not_Invented":
        partition_summary[
            "Label_Availability_Pending"
        ].sum() == 8646,

    "No_Records_Authorized_For_Fitting":
        partition_summary[
            "Authorized_For_Fitting"
        ].sum() == 0,

    "Model_Training_Disabled":
        MODEL_TRAINING_ENABLED is False
}

partition_results = pd.DataFrame([

    {
        "Validation_Check": name,
        "Result": "PASS" if passed else "REVIEW"
    }

    for name, passed in partition_checks.items()
])

print("\nCHRONOLOGICAL PARTITION CHECKS")

print(
    partition_results.to_string(index=False)
)

partition_passed = int(
    partition_results["Result"].eq("PASS").sum()
)

partition_failed = (
    len(partition_results) - partition_passed
)

print(f"\nPartition checks passed: {partition_passed}")
print(f"Partition checks requiring review: {partition_failed}")

# --------------------------------------------------
# 12. Document temporal boundary decisions
# --------------------------------------------------

boundary_summary = pd.DataFrame([

    {
        "Boundary": "Validation_Start",
        "Timestamp": validation_start,
        "Status": "Provisional"
    },

    {
        "Boundary": "Test_Start",
        "Timestamp": test_start,
        "Status": "Provisional"
    },

    {
        "Boundary": "Observation_Cutoff",
        "Timestamp": observation_cutoff,
        "Status": "Approved_Prototype"
    }
])

# --------------------------------------------------
# 13. Export aggregate evidence
# --------------------------------------------------

partition_reports = {

    "stage11_chronological_partition_summary.csv":
        partition_summary,

    "stage11_chronological_partition_checks.csv":
        partition_results,

    "stage11_temporal_boundaries.csv":
        boundary_summary
}

for filename, dataframe in partition_reports.items():

    dataframe.to_csv(
        REPORTS_DIR / filename,
        index=False
    )

    print(f"Saved: {filename}")

if partition_failed:

    raise ValueError(
        "Chronological partition checks require review."
    )

# --------------------------------------------------
# 14. Final status
# --------------------------------------------------

print("\nFINAL STATUS - PART F")

print("Provisional chronological partitions created: Yes")
print("Random splitting performed: No")
print("Historical records retained: 8646")
print("Outcome boundary conflicts investigated: Yes")
print("Records removed: No")
print("Missing values imputed: No")
print("Predictors scaled or encoded: No")
print("Record-level partitions exported: No")
print("Label availability verified: No")
print("Model fitting authorized: No")
print("Model trained: No")
print("Formal dataset approval: Pending")


# ==================================================
# PART G: PROVISIONAL DATASET EXPORT AND VALIDATION
# ==================================================

import hashlib

print("\n" + "=" * 65)
print("PART G: PROVISIONAL DATASET EXPORT")
print("=" * 65)

# --------------------------------------------------
# 1. Create dedicated provisional export directory
# --------------------------------------------------

EXPORT_DIR = (
    PROCESSED_DIR
    / "stage11_provisional"
)

EXPORT_DIR.mkdir(
    parents=True,
    exist_ok=True
)

# --------------------------------------------------
# 2. Preserve the complete historical population
# --------------------------------------------------

final_metadata = (
    metadata_partitioned.copy(deep=True)
)

# Event-time condition only.
# This is NOT verified label availability.

final_metadata["Outcome_Event_Boundary_Passed"] = (
    ~final_metadata["Outcome_Boundary_Conflict"]
)

# Assess input computability independently of
# retrospective outcome-related correction flags.

original_pickup_valid = (
    final_metadata[
        "Original_Scoring_Time_Candidate"
    ].notna()
)

original_deadline_valid = (
    final_metadata[
        "Deadline_Original_Parsed"
    ].notna()
)

original_chronology_valid = (
    final_metadata["Deadline_Original_Parsed"]
    .ge(
        final_metadata[
            "Original_Scoring_Time_Candidate"
        ]
    )
)

final_metadata["Original_Time_Inputs_Computable"] = (
    original_pickup_valid
    & original_deadline_valid
    & original_chronology_valid
)

final_metadata["All_Predictors_Computable"] = (
    ~final_metadata["Incomplete_Features"]
)

# --------------------------------------------------
# 3. Construct combined retrospective review flag
# --------------------------------------------------
# This is an audit indicator only.
# It is not a live scoring eligibility rule.

final_metadata["Combined_Audit_Review"] = (

    final_metadata["Feature_Review_Required"]

    | final_metadata["Incomplete_Features"]

    | final_metadata["Outcome_Boundary_Conflict"]

    | final_metadata["Partition_Assignment_Review"]
)

final_metadata["Dataset_Status"] = (
    "Provisional_Not_Approved_For_Fitting"
)

final_metadata["Model_Fitting_Authorized"] = False

# --------------------------------------------------
# 4. Investigate overlapping review categories
# --------------------------------------------------

review_columns = [

    "Feature_Review_Required",

    "Incomplete_Features",

    "Outcome_Boundary_Conflict",

    "Partition_Assignment_Review"
]

review_population = final_metadata[
    review_columns + ["Partition"]
].copy()

review_population[TARGET_COLUMN] = (
    y_final_provisional[TARGET_COLUMN]
)

review_overlap = (

    review_population

    .groupby(
        ["Partition"] + review_columns,
        dropna=False
    )

    .agg(
        Shipment_Count=(TARGET_COLUMN, "size"),
        Late_Count=(TARGET_COLUMN, "sum")
    )

    .reset_index()
)

review_overlap["On_Time_Count"] = (
    review_overlap["Shipment_Count"]
    - review_overlap["Late_Count"]
)

# --------------------------------------------------
# 5. Summarize temporal and feature review status
# --------------------------------------------------

final_partition_records = []

for partition_name in [
    "Train",
    "Validation",
    "Test"
]:

    mask = final_metadata[
        "Partition"
    ].eq(partition_name)

    subset = final_metadata.loc[mask]

    target_subset = (
        y_final_provisional.loc[mask, TARGET_COLUMN]
    )

    event_pass = subset[
        "Outcome_Event_Boundary_Passed"
    ]

    combined_review = subset[
        "Combined_Audit_Review"
    ]

    event_pass_count = int(event_pass.sum())

    event_pass_late = int(
        target_subset.loc[event_pass].eq(1).sum()
    )

    final_partition_records.append({

        "Partition": partition_name,

        "Total_Records": len(subset),

        "Outcome_Boundary_Conflicts": int(
            subset["Outcome_Boundary_Conflict"].sum()
        ),

        "Outcome_Event_Boundary_Passed":
            event_pass_count,

        "Event_Boundary_Passed_Late":
            event_pass_late,

        "Event_Boundary_Passed_On_Time":
            event_pass_count - event_pass_late,

        "Event_Boundary_Passed_Late_Rate": (
            round(
                event_pass_late
                / event_pass_count * 100,
                4
            )
            if event_pass_count else np.nan
        ),

        "Feature_Review_Required": int(
            subset["Feature_Review_Required"].sum()
        ),

        "Incomplete_Feature_Rows": int(
            subset["Incomplete_Features"].sum()
        ),

        "Partition_Assignment_Review": int(
            subset["Partition_Assignment_Review"].sum()
        ),

        "Combined_Audit_Review": int(
            combined_review.sum()
        ),

        "Without_Combined_Audit_Flags": int(
            (~combined_review).sum()
        ),

        "Original_Time_Inputs_Computable": int(
            subset[
                "Original_Time_Inputs_Computable"
            ].sum()
        ),

        "All_Predictors_Computable": int(
            subset["All_Predictors_Computable"].sum()
        ),

        "Label_Availability_Pending": int(
            subset["Label_Availability_Pending"].sum()
        ),

        "Authorized_For_Model_Fitting": 0
    })

final_partition_summary = pd.DataFrame(
    final_partition_records
)

print("\nFINAL PARTITION GOVERNANCE SUMMARY")

print(
    final_partition_summary.to_string(index=False)
)

# --------------------------------------------------
# 6. Assemble complete and partitioned datasets
# --------------------------------------------------

export_datasets = {

    "all": {

        "X": X_final_provisional.copy(),

        "y": y_final_provisional.copy(),

        "metadata": final_metadata.copy()
    }
}

for partition_name in [
    "Train",
    "Validation",
    "Test"
]:

    mask = final_metadata[
        "Partition"
    ].eq(partition_name)

    export_datasets[
        partition_name.lower()
    ] = {

        "X": X_final_provisional.loc[mask].copy(),

        "y": y_final_provisional.loc[mask].copy(),

        "metadata": final_metadata.loc[mask].copy()
    }

# --------------------------------------------------
# 7. Validate alignment before writing files
# --------------------------------------------------

for dataset_name, components in export_datasets.items():

    assert components["X"].index.equals(
        components["y"].index
    )

    assert components["X"].index.equals(
        components["metadata"].index
    )

    assert components["X"].columns.tolist() == (
        BASELINE_FEATURES
    )

    assert components["y"].columns.tolist() == (
        [TARGET_COLUMN]
    )

    assert components["metadata"][
        "Shipment_ID"
    ].is_unique

    assert not components["metadata"][
        "Model_Fitting_Authorized"
    ].any()

# --------------------------------------------------
# 8. Export local record-level datasets
# --------------------------------------------------

manifest_records = []

def calculate_sha256(file_path):

    digest = hashlib.sha256()

    with open(file_path, "rb") as file:

        for block in iter(
            lambda: file.read(65536),
            b""
        ):

            digest.update(block)

    return digest.hexdigest()


for dataset_name, components in export_datasets.items():

    for component_name, dataframe in components.items():

        filename = (
            f"{dataset_name}_{component_name}"
            "_provisional.csv"
        )

        file_path = EXPORT_DIR / filename

        dataframe.to_csv(
            file_path,
            index=False
        )

        # Reload as text to preserve identifier formats
        # and validate serialized cell values.

        reloaded = pd.read_csv(
            file_path,
            dtype=str,
            keep_default_na=False
        )

        # Compare with the expected CSV representation.

        from io import StringIO

        expected_serialized = pd.read_csv(

            StringIO(
                dataframe.to_csv(index=False)
            ),

            dtype=str,

            keep_default_na=False
        )

        content_verified = reloaded.equals(
            expected_serialized
        )

        if not content_verified:

            raise ValueError(
                f"Export content mismatch: {filename}"
            )

        manifest_records.append({

            "Dataset": dataset_name,

            "Component": component_name,

            "Filename": filename,

            "Rows": len(reloaded),

            "Columns": len(reloaded.columns),

            "File_Size_Bytes":
                file_path.stat().st_size,

            "SHA256":
                calculate_sha256(file_path),

            "Readback_Verified":
                content_verified,

            "Dataset_Status":
                "Provisional",

            "Model_Fitting_Authorized":
                False
        })

        print(f"Exported and verified: {filename}")

export_manifest = pd.DataFrame(
    manifest_records
)

# --------------------------------------------------
# 9. Perform final validation checks
# --------------------------------------------------

final_checks = {

    "Historical_Population_8646":
        len(final_metadata) == 8646,

    "Predictor_Matrix_8646_By_10":
        X_final_provisional.shape == (8646, 10),

    "Target_Matrix_8646_By_1":
        y_final_provisional.shape == (8646, 1),

    "Unique_Shipment_IDs":
        final_metadata["Shipment_ID"].is_unique,

    "Metadata_Row_Order_Preserved":
        final_metadata["Dataset_Row_ID"].equals(
            metadata["Dataset_Row_ID"]
        ),

    "Train_Records_6052":
        len(export_datasets["train"]["X"]) == 6052,

    "Validation_Records_1297":
        len(export_datasets["validation"]["X"]) == 1297,

    "Test_Records_1297":
        len(export_datasets["test"]["X"]) == 1297,

    "On_Time_Count_7097":
        y_final_provisional[TARGET_COLUMN]
        .eq(0).sum() == 7097,

    "Late_Count_1549":
        y_final_provisional[TARGET_COLUMN]
        .eq(1).sum() == 1549,

    "Outcome_Boundary_Conflicts_176":
        final_metadata[
            "Outcome_Boundary_Conflict"
        ].sum() == 176,

    "Event_Boundary_Passed_8470":
        final_metadata[
            "Outcome_Event_Boundary_Passed"
        ].sum() == 8470,

    "Partition_Assignment_Review_8":
        final_metadata[
            "Partition_Assignment_Review"
        ].sum() == 8,

    "Flagged_Shipments_20":
        final_metadata[
            "Feature_Review_Required"
        ].sum() == 20,

    "Incomplete_Feature_Rows_13":
        final_metadata[
            "Incomplete_Features"
        ].sum() == 13,

    "Review_Overlap_Reconciles":
        review_overlap["Shipment_Count"]
        .sum() == 8646,

    "Combined_Review_Counts_Reconcile":
        (
            final_partition_summary[
                "Combined_Audit_Review"
            ].sum()
            +
            final_partition_summary[
                "Without_Combined_Audit_Flags"
            ].sum()
        ) == 8646,

    "All_Partition_Counts_Reconcile":
        final_partition_summary[
            "Total_Records"
        ].sum() == 8646,

    "Label_Availability_Remains_Pending":
        final_metadata[
            "Label_Availability_Pending"
        ].sum() == 8646,

    "No_Verified_Label_Times_Invented":
        final_metadata[
            "Verified_Label_Available_At"
        ].isna().all(),

    "Twelve_Dataset_Files_Exported":
        len(export_manifest) == 12,

    "All_Exported_Files_Readback_Verified":
        export_manifest[
            "Readback_Verified"
        ].all(),

    "All_Exported_Files_Hashed":
        export_manifest["SHA256"]
        .str.fullmatch(r"[a-f0-9]{64}")
        .all(),

    "No_Restricted_Predictors":
        not bool(
            restricted_columns
            & set(X_final_provisional.columns)
        ),

    "No_Records_Authorized_For_Fitting":
        not final_metadata[
            "Model_Fitting_Authorized"
        ].any(),

    "Model_Training_Disabled":
        MODEL_TRAINING_ENABLED is False
}

final_results = pd.DataFrame([

    {
        "Validation_Check": name,
        "Result": "PASS" if passed else "REVIEW"
    }

    for name, passed in final_checks.items()
])

final_passed = int(
    final_results["Result"].eq("PASS").sum()
)

final_failed = len(final_results) - final_passed

print("\nFINAL DATASET VALIDATION CHECKS")

print(final_results.to_string(index=False))

print(f"\nFinal checks passed: {final_passed}")
print(f"Final checks requiring review: {final_failed}")

# --------------------------------------------------
# 10. Generate final aggregate summary
# --------------------------------------------------

final_summary = pd.DataFrame([

    {
        "Metric": "Historical_Records",
        "Value": len(final_metadata)
    },

    {
        "Metric": "Predictor_Columns",
        "Value": X_final_provisional.shape[1]
    },

    {
        "Metric": "Target_Columns",
        "Value": y_final_provisional.shape[1]
    },

    {
        "Metric": "Final_Metadata_Columns",
        "Value": final_metadata.shape[1]
    },

    {
        "Metric": "On_Time",
        "Value": 7097
    },

    {
        "Metric": "Late",
        "Value": 1549
    },

    {
        "Metric": "Outcome_Boundary_Conflicts",
        "Value": int(
            final_metadata[
                "Outcome_Boundary_Conflict"
            ].sum()
        )
    },

    {
        "Metric": "Outcome_Event_Boundary_Passed",
        "Value": int(
            final_metadata[
                "Outcome_Event_Boundary_Passed"
            ].sum()
        )
    },

    {
        "Metric": "Combined_Audit_Review",
        "Value": int(
            final_metadata[
                "Combined_Audit_Review"
            ].sum()
        )
    },

    {
        "Metric": "Without_Combined_Audit_Flags",
        "Value": int(
            (~final_metadata[
                "Combined_Audit_Review"
            ]).sum()
        )
    },

    {
        "Metric": "Records_Removed",
        "Value": 0
    },

    {
        "Metric": "Exported_Dataset_Files",
        "Value": len(export_manifest)
    },

    {
        "Metric": "Verified_Label_Availability",
        "Value": 0
    },

    {
        "Metric": "Authorized_For_Model_Fitting",
        "Value": 0
    },

    {
        "Metric": "Model_Trained",
        "Value": "No"
    },

    {
        "Metric": "Dataset_Approval",
        "Value": "Pending"
    }
])

# --------------------------------------------------
# 11. Export aggregate evidence
# --------------------------------------------------

final_reports = {

    "stage11_final_partition_governance.csv":
        final_partition_summary,

    "stage11_final_review_overlap.csv":
        review_overlap,

    "stage11_export_manifest.csv":
        export_manifest,

    "stage11_final_validation_checks.csv":
        final_results,

    "stage11_final_dataset_summary.csv":
        final_summary
}

for filename, dataframe in final_reports.items():

    dataframe.to_csv(
        REPORTS_DIR / filename,
        index=False
    )

    print(f"Saved: {filename}")

if final_failed:

    raise ValueError(
        "Final validation requires review. "
        "Exported files must not be used."
    )

# --------------------------------------------------
# 12. Final Stage 11 technical status
# --------------------------------------------------

print("\nFINAL STATUS - PART G")

print("Provisional dataset preparation completed: Yes")
print("Historical records retained: 8646")
print("Provisional predictors: 10")
print("Chronological partitions: 3")
print("Local dataset files exported: 12")
print("Outcome boundary conflicts retained: 176")
print("Export content readback verified: Yes")
print("Dataset file hashes generated: Yes")
print("Historical records removed: No")
print("Missing values imputed: No")
print("Outliers removed or capped: No")
print("Predictors scaled or encoded: No")
print("Label availability verified: No")
print("Model fitting authorized: No")
print("Model trained: No")
print("Formal dataset approval: Pending")



