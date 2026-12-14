
"""
Stage 12A — DA and DS Reconciliation Review

Compare the DA recovery workbook timestamp corrections
with Stage 9D historical modelling labels.

Related Jira: G5ITP-26 and G5ITP-31

No model training.
No modification of source data.
"""

from pathlib import Path

import pandas as pd


# ==========================================================
# PART A — CONFIGURATION
# ==========================================================

ROOT_DIR = Path(__file__).resolve().parents[1]
REPORTS_DIR = ROOT_DIR / "reports"

DA_PATH = REPORTS_DIR / "da_timestamp_corrections_v0.1.csv"

DS_PATH = REPORTS_DIR / "corrected_historical_labels.csv"

EXPECTED_CORRECTIONS = 12
EXPECTED_RESTORED_LATE = 5
EXPECTED_ELIGIBLE = 8646

MODEL_TRAINING_ENABLED = False

print("=" * 65)
print("STAGE 12A — DA AND DS RECONCILIATION REVIEW")
print("=" * 65)


# ==========================================================
# PART B — LOAD RECONCILIATION EVIDENCE
# ==========================================================

for path in [DA_PATH, DS_PATH]:
    if not path.exists():
        raise FileNotFoundError(f"Required file not found: {path}")

da = pd.read_csv(
    DA_PATH,
    dtype={"Shipment_ID": "string"}
)

ds = pd.read_csv(
    DS_PATH,
    dtype={"Shipment_ID": "string"}
)

print("\nDA correction dataset:")
print(f"Rows: {len(da):,}")
print(f"Columns: {len(da.columns)}")

print("\nDS historical label dataset:")
print(f"Rows: {len(ds):,}")
print(f"Columns: {len(ds.columns)}")

print("\nDA columns:")
print(da.columns.tolist())

print("\nDS columns:")
print(ds.columns.tolist())


# ==========================================================
# PART C — INITIAL VALIDATION
# ==========================================================

checks = {
    "DA_Contains_12_Corrections":
        len(da) == EXPECTED_CORRECTIONS,

    "DA_Shipment_IDs_Unique":
        da["Shipment_ID"].is_unique,

    "DA_Shipment_IDs_Not_Missing":
        da["Shipment_ID"].notna().all(),

    "DS_Contains_8646_Labels":
        len(ds) == EXPECTED_ELIGIBLE,

    "DS_Shipment_IDs_Unique":
        ds["Shipment_ID"].is_unique,

    "DS_Shipment_IDs_Not_Missing":
        ds["Shipment_ID"].notna().all(),

    "All_DA_Corrections_Found_In_DS":
        da["Shipment_ID"].isin(ds["Shipment_ID"]).all(),

    "Model_Training_Disabled":
        not MODEL_TRAINING_ENABLED
}

validation_results = pd.DataFrame([
    {
        "Validation_Check": name,
        "Result": "PASS" if result else "FAIL"
    }
    for name, result in checks.items()
])

print("\nINITIAL VALIDATION RESULTS")
print("-" * 65)

print(validation_results.to_string(index=False))

passed = validation_results["Result"].eq("PASS").sum()

print(f"\nChecks passed: {passed}/{len(validation_results)}")

if not all(checks.values()):
    raise ValueError(
        "Initial reconciliation checks failed. "
        "Investigate before proceeding."
    )

print("\nInitial reconciliation validation completed.")
print("No source files modified.")
print("No model trained.")


# ==========================================================
# PART D — DETAILED DA AND DS TIMESTAMP RECONCILIATION
# ==========================================================

print("\n" + "=" * 65)
print("PART D: DETAILED TIMESTAMP RECONCILIATION")
print("=" * 65)


# ----------------------------------------------------------
# D1 — Preserve initial validation evidence
# ----------------------------------------------------------

validation_results.to_csv(
    REPORTS_DIR / "stage12a_initial_validation_checks.csv",
    index=False
)


# ----------------------------------------------------------
# D2 — Verify required columns
# ----------------------------------------------------------

required_da_columns = [
    "Shipment_ID",
    "Raw_pickup",
    "Raw_actual",
    "Corrected_pickup",
    "Corrected_actual",
    "Original_deadline",
    "New_eligible",
    "Outcome"
]

required_ds_columns = [
    "Shipment_ID",
    "Pickup_DateTime",
    "Delivery_DateTime",
    "Pickup_Corrected",
    "Actual_Corrected",
    "Deadline",
    "Actual_Source",
    "Swap_Verified",
    "Previous_Eligible_Reconstructed",
    "OTD_Eligible",
    "Late_Delivery"
]

for name, dataset, required in [
    ("DA", da, required_da_columns),
    ("DS", ds, required_ds_columns)
]:

    missing = set(required) - set(dataset.columns)

    if missing:

        raise ValueError(
            f"{name} missing required columns: {missing}"
        )


# ----------------------------------------------------------
# D3 — Prepare independent comparison copies
# ----------------------------------------------------------

da_review = da[required_da_columns].copy()

ds_review = ds[required_ds_columns].copy()

da_review = da_review.rename(columns={
    column: f"DA_{column}"
    for column in da_review.columns
    if column != "Shipment_ID"
})

ds_review = ds_review.rename(columns={
    column: f"DS_{column}"
    for column in ds_review.columns
    if column != "Shipment_ID"
})


# ----------------------------------------------------------
# D4 — Merge the 12 correction records
# ----------------------------------------------------------

comparison = da_review.merge(
    ds_review,
    on="Shipment_ID",
    how="left",
    validate="one_to_one",
    indicator=True
)

matched_records = int(
    comparison["_merge"].eq("both").sum()
)

print(f"\nDA correction records: {len(da_review)}")
print(f"Matched DS records: {matched_records}")


# ----------------------------------------------------------
# D5 — Define timestamp comparisons
# ----------------------------------------------------------

timestamp_pairs = {

    "Raw_Pickup_Match": (
        "DA_Raw_pickup",
        "DS_Pickup_DateTime"
    ),

    "Raw_Actual_Match": (
        "DA_Raw_actual",
        "DS_Delivery_DateTime"
    ),

    "Corrected_Pickup_Match": (
        "DA_Corrected_pickup",
        "DS_Pickup_Corrected"
    ),

    "Corrected_Actual_Match": (
        "DA_Corrected_actual",
        "DS_Actual_Corrected"
    ),

    "Deadline_Match": (
        "DA_Original_deadline",
        "DS_Deadline"
    )
}


# ----------------------------------------------------------
# D6 — Compare timestamps
# ----------------------------------------------------------

for result_column, columns in timestamp_pairs.items():

    da_column, ds_column = columns

    da_timestamp = pd.to_datetime(
        comparison[da_column],
        format="ISO8601",
        errors="coerce"
    )

    ds_timestamp = pd.to_datetime(
        comparison[ds_column],
        format="ISO8601",
        errors="coerce"
    )

    comparison[result_column] = (
        da_timestamp.notna()
        & ds_timestamp.notna()
        & da_timestamp.eq(ds_timestamp)
    )

    comparison[f"{result_column}_Parse_Failures"] = (
        da_timestamp.isna()
        | ds_timestamp.isna()
    )


# ----------------------------------------------------------
# D7 — Verify corrected timestamp chronology
# ----------------------------------------------------------

corrected_pickup = pd.to_datetime(
    comparison["DA_Corrected_pickup"],
    format="ISO8601",
    errors="coerce"
)

corrected_actual = pd.to_datetime(
    comparison["DA_Corrected_actual"],
    format="ISO8601",
    errors="coerce"
)

deadline = pd.to_datetime(
    comparison["DA_Original_deadline"],
    format="ISO8601",
    errors="coerce"
)

comparison["Corrected_Chronology_Valid"] = (
    corrected_pickup.notna()
    & corrected_actual.notna()
    & deadline.notna()
    & corrected_actual.ge(corrected_pickup)
    & deadline.ge(corrected_pickup)
)

comparison["Deadline_18_00_Valid"] = (
    deadline.notna()
    & deadline.dt.hour.eq(18)
    & deadline.dt.minute.eq(0)
    & deadline.dt.second.eq(0)
    & deadline.dt.microsecond.eq(0)
    & deadline.dt.nanosecond.eq(0)
)


# ----------------------------------------------------------
# D8 — Independently reconstruct the binary target
# ----------------------------------------------------------

valid_target_inputs = (
    corrected_actual.notna()
    & deadline.notna()
    & comparison["Corrected_Chronology_Valid"]
    & comparison["Deadline_18_00_Valid"]
)

comparison["DA_Reconstructed_Late_Delivery"] = (
    corrected_actual.gt(deadline)
    .where(valid_target_inputs)
    .astype("Int64")
)

ds_target = pd.to_numeric(
    comparison["DS_Late_Delivery"],
    errors="coerce"
)

comparison["Reconstructed_Target_Match"] = (
    comparison["DA_Reconstructed_Late_Delivery"]
    .eq(ds_target)
    .fillna(False)
)


# ----------------------------------------------------------
# D9 — Inspect eligibility and outcome encodings
# ----------------------------------------------------------

print("\nDA New_eligible values:")

print(
    comparison["DA_New_eligible"]
    .value_counts(dropna=False)
    .to_string()
)

print("\nDA Outcome values:")

print(
    comparison["DA_Outcome"]
    .value_counts(dropna=False)
    .to_string()
)

print("\nDS previous eligibility values:")

print(
    comparison["DS_Previous_Eligible_Reconstructed"]
    .value_counts(dropna=False)
    .to_string()
)

print("\nDS corrected eligibility values:")

print(
    comparison["DS_OTD_Eligible"]
    .value_counts(dropna=False)
    .to_string()
)

print("\nDS swap verification values:")

print(
    comparison["DS_Swap_Verified"]
    .value_counts(dropna=False)
    .to_string()
)


# ----------------------------------------------------------
# D10 — Generate aggregate comparison results
# ----------------------------------------------------------

comparison_columns = list(timestamp_pairs.keys()) + [
    "Corrected_Chronology_Valid",
    "Deadline_18_00_Valid",
    "Reconstructed_Target_Match"
]

summary_rows = []

for column in comparison_columns:

    matches = int(
        comparison[column].fillna(False).sum()
    )

    summary_rows.append({

        "Comparison": column,

        "Records_Checked": len(comparison),

        "Matched": matches,

        "Unmatched": len(comparison) - matches,

        "Result": (
            "PASS"
            if matches == EXPECTED_CORRECTIONS
            else "REVIEW"
        )
    })

timestamp_summary = pd.DataFrame(summary_rows)

print("\nDETAILED RECONCILIATION RESULTS")
print("-" * 65)

print(
    timestamp_summary.to_string(index=False)
)


# ----------------------------------------------------------
# D11 — Export reconciliation evidence
# ----------------------------------------------------------

timestamp_summary.to_csv(
    REPORTS_DIR / "stage12a_timestamp_comparison_summary.csv",
    index=False
)

comparison.to_csv(
    REPORTS_DIR / "stage12a_shipment_comparison_audit.csv",
    index=False
)

parse_summary = pd.DataFrame([

    {
        "Comparison": column,
        "Parse_Failures": int(
            comparison[
                f"{column}_Parse_Failures"
            ].sum()
        )
    }

    for column in timestamp_pairs
])

parse_summary.to_csv(
    REPORTS_DIR / "stage12a_timestamp_parse_summary.csv",
    index=False
)


# ----------------------------------------------------------
# D12 — Reconciliation status
# ----------------------------------------------------------

passed_comparisons = int(
    timestamp_summary["Result"].eq("PASS").sum()
)

print("\n" + "=" * 65)
print("PART D STATUS")
print("=" * 65)

print(
    f"Detailed comparisons passed: "
    f"{passed_comparisons}/{len(timestamp_summary)}"
)

print(f"Shipment records compared: {len(comparison)}")

print("DA eligibility interpretation: Pending")
print("DA outcome encoding validation: Pending")
print("Source data modified: No")
print("Model trained: No")
print("Formal dataset approval: Pending")



# ==========================================================
# PART E1 — ELIGIBILITY AND OUTCOME VALIDATION
# ==========================================================

print("\n" + "=" * 65)
print("PART E1: ELIGIBILITY AND OUTCOME VALIDATION")
print("=" * 65)

if not timestamp_summary["Result"].eq("PASS").all():
    raise ValueError(
        "Resolve Part D discrepancies before proceeding."
    )

eligibility_review = comparison.copy()


# ----------------------------------------------------------
# E1.1 — Standardise boolean values
# ----------------------------------------------------------

def normalise_boolean(series):

    return (
        series.astype("string")
        .str.strip()
        .str.casefold()
        .map({
            "true": True,
            "false": False,
            "1": True,
            "0": False,
            "1.0": True,
            "0.0": False,
            "yes": True,
            "no": False
        })
        .astype("boolean")
    )


# ----------------------------------------------------------
# E1.2 — Interpret DA newly eligible classification
# ----------------------------------------------------------

da_eligibility = (
    eligibility_review["DA_New_eligible"]
    .astype("string")
    .str.strip()
    .str.casefold()
    .str.replace(r"[–—−]", "-", regex=True)
    .str.replace(r"\s+", " ", regex=True)
)

eligibility_review["DA_Newly_Eligible"] = (
    da_eligibility.map({
        "no": False,
        "yes - recovered late eligibility": True
    }).astype("boolean")
)


# ----------------------------------------------------------
# E1.3 — Reconstruct DS newly eligible classification
# ----------------------------------------------------------

previous_eligible = normalise_boolean(
    eligibility_review[
        "DS_Previous_Eligible_Reconstructed"
    ]
)

current_eligible = normalise_boolean(
    eligibility_review["DS_OTD_Eligible"]
)

swap_verified = normalise_boolean(
    eligibility_review["DS_Swap_Verified"]
)

eligibility_review["DS_Newly_Eligible"] = (
    current_eligible & ~previous_eligible
)

eligibility_review["New_Eligibility_Match"] = (
    eligibility_review["DA_Newly_Eligible"]
    .eq(eligibility_review["DS_Newly_Eligible"])
    .fillna(False)
)


# ----------------------------------------------------------
# E1.4 — Standardise DA delivery outcomes
# ----------------------------------------------------------

eligibility_review["DA_Outcome_Binary"] = (
    eligibility_review["DA_Outcome"]
    .astype("string")
    .str.strip()
    .str.casefold()
    .map({
        "on time": 0,
        "late": 1
    })
    .astype("Int64")
)

ds_outcome = pd.to_numeric(
    eligibility_review["DS_Late_Delivery"],
    errors="coerce"
)

eligibility_review["Outcome_Match"] = (
    eligibility_review["DA_Outcome_Binary"]
    .eq(ds_outcome)
    .fillna(False)
)


# ----------------------------------------------------------
# E1.5 — Identify newly recovered shipments
# ----------------------------------------------------------

recovered_mask = (
    eligibility_review["DS_Newly_Eligible"]
    .fillna(False)
)

recovered_shipments = eligibility_review.loc[
    recovered_mask
].copy()

recovered_late_count = int(
    recovered_shipments["DS_Late_Delivery"]
    .astype(int)
    .eq(1)
    .sum()
)

da_recovered_count = int(
    eligibility_review["DA_Newly_Eligible"]
    .fillna(False)
    .sum()
)

ds_recovered_count = len(recovered_shipments)


# ----------------------------------------------------------
# E1.6 — Validate historical population
# ----------------------------------------------------------

historical_target = pd.to_numeric(
    ds["Late_Delivery"],
    errors="coerce"
)

historical_records = len(ds)

historical_on_time = int(
    historical_target.eq(0).sum()
)

historical_late = int(
    historical_target.eq(1).sum()
)

historical_late_rate = (
    historical_late / historical_records * 100
)


# ----------------------------------------------------------
# E1.7 — Eligibility validation checks
# ----------------------------------------------------------

eligibility_checks = {

    "DA_Eligibility_Encoding_Recognised":
        eligibility_review[
            "DA_Newly_Eligible"
        ].notna().all(),

    "DS_Previous_Eligibility_Recognised":
        previous_eligible.notna().all(),

    "DS_Current_Eligibility_Recognised":
        current_eligible.notna().all(),

    "DA_Outcome_Encoding_Recognised":
        eligibility_review[
            "DA_Outcome_Binary"
        ].notna().all(),

    "All_12_Shipments_Currently_Eligible":
        current_eligible.fillna(False).all(),

    "All_12_Timestamp_Swaps_Verified_In_DS":
        swap_verified.fillna(False).all(),

    "Individual_New_Eligibility_Agreement":
        eligibility_review[
            "New_Eligibility_Match"
        ].all(),

    "Individual_Outcome_Agreement":
        eligibility_review[
            "Outcome_Match"
        ].all(),

    "DA_Five_Newly_Eligible":
        da_recovered_count == 5,

    "DS_Five_Newly_Eligible":
        ds_recovered_count == 5,

    "Seven_Previously_Eligible":
        int(previous_eligible.fillna(False).sum()) == 7,

    "All_Five_Recovered_Shipments_Late":
        recovered_late_count == 5,

    "Historical_Population_8646":
        historical_records == 8646,

    "Historical_On_Time_7097":
        historical_on_time == 7097,

    "Historical_Late_1549":
        historical_late == 1549,

    "Historical_Shipment_IDs_Unique":
        ds["Shipment_ID"].is_unique,

    "Historical_Target_Valid":
        historical_target.isin([0, 1]).all()
}

eligibility_results = pd.DataFrame([

    {
        "Validation_Check": name,
        "Result": "PASS" if passed else "FAIL"
    }

    for name, passed in eligibility_checks.items()
])


# ----------------------------------------------------------
# E1.8 — Generate aggregate summary
# ----------------------------------------------------------

eligibility_summary = pd.DataFrame([

    ("DA_Correction_Records", len(eligibility_review)),

    ("DA_Newly_Eligible", da_recovered_count),

    ("DS_Newly_Eligible", ds_recovered_count),

    ("Previously_Eligible",
     int(previous_eligible.fillna(False).sum())),

    ("Individual_Eligibility_Matches",
     int(eligibility_review[
         "New_Eligibility_Match"
     ].sum())),

    ("Individual_Outcome_Matches",
     int(eligibility_review[
         "Outcome_Match"
     ].sum())),

    ("Recovered_Late_Shipments",
     recovered_late_count),

    ("Historical_Records", historical_records),

    ("Historical_On_Time", historical_on_time),

    ("Historical_Late", historical_late),

    ("Historical_Late_Rate_Percentage",
     round(historical_late_rate, 4))

], columns=["Metric", "Value"])


# ----------------------------------------------------------
# E1.9 — Export validation evidence
# ----------------------------------------------------------

eligibility_results.to_csv(
    REPORTS_DIR /
    "stage12a_eligibility_validation_checks.csv",
    index=False
)

eligibility_summary.to_csv(
    REPORTS_DIR /
    "stage12a_eligibility_reconciliation_summary.csv",
    index=False
)

eligibility_review.to_csv(
    REPORTS_DIR /
    "stage12a_eligibility_shipment_audit.csv",
    index=False
)


# ----------------------------------------------------------
# E1.10 — Display results
# ----------------------------------------------------------

print("\nELIGIBILITY VALIDATION CHECKS")

print(
    eligibility_results.to_string(index=False)
)

print("\nELIGIBILITY RECONCILIATION SUMMARY")

print(
    eligibility_summary.to_string(index=False)
)

eligibility_passed = int(
    eligibility_results["Result"].eq("PASS").sum()
)

print(
    f"\nEligibility checks passed: "
    f"{eligibility_passed}/{len(eligibility_results)}"
)

if not eligibility_results["Result"].eq("PASS").all():

    raise ValueError(
        "Eligibility reconciliation requires investigation."
    )

print("\nPART E1 COMPLETED")
print("Historical labels modified: No")
print("Additional shipments inserted: No")
print("Model trained: No")
print("Formal dataset approval: Pending")



# ==========================================================
# PART E2 — SCORING-TIME FEATURE IMPACT ASSESSMENT
# ==========================================================

print("\n" + "=" * 65)
print("PART E2: SCORING-TIME FEATURE IMPACT")
print("=" * 65)

if not eligibility_results["Result"].eq("PASS").all():
    raise ValueError(
        "Complete Part E1 validation before proceeding."
    )


# ----------------------------------------------------------
# E2.1 — Load historical labels and corrected shipment IDs
# ----------------------------------------------------------

impact_ids = eligibility_review[
    ["Shipment_ID"]
].copy()

feature_impact = impact_ids.merge(
    ds[
        [
            "Shipment_ID",
            "Pickup_DateTime",
            "Pickup_Corrected",
            "Deadline",
            "Late_Delivery"
        ]
    ],
    on="Shipment_ID",
    how="left",
    validate="one_to_one"
)


# ----------------------------------------------------------
# E2.2 — Parse timestamps for retrospective comparison
# ----------------------------------------------------------

original_pickup = pd.to_datetime(
    feature_impact["Pickup_DateTime"],
    format="ISO8601",
    errors="coerce"
)

corrected_pickup = pd.to_datetime(
    feature_impact["Pickup_Corrected"],
    format="ISO8601",
    errors="coerce"
)

deadline = pd.to_datetime(
    feature_impact["Deadline"],
    format="ISO8601",
    errors="coerce"
)

if (
    original_pickup.isna().any()
    or corrected_pickup.isna().any()
    or deadline.isna().any()
):
    raise ValueError(
        "Timestamp parsing requires investigation."
    )


# ----------------------------------------------------------
# E2.3 — Calculate timestamp differences
# ----------------------------------------------------------

feature_impact["Pickup_Difference_Hours"] = (
    (corrected_pickup - original_pickup)
    .dt.total_seconds() / 3600
)

feature_impact["Pickup_Timestamp_Changed"] = (
    original_pickup.ne(corrected_pickup)
)


# ----------------------------------------------------------
# E2.4 — Compare pickup hour
# ----------------------------------------------------------

feature_impact["Original_Pickup_Hour"] = (
    original_pickup.dt.hour
)

feature_impact["Corrected_Pickup_Hour"] = (
    corrected_pickup.dt.hour
)


# ----------------------------------------------------------
# E2.5 — Compare pickup day of week
# ----------------------------------------------------------

feature_impact["Original_Pickup_DayOfWeek"] = (
    original_pickup.dt.dayofweek
)

feature_impact["Corrected_Pickup_DayOfWeek"] = (
    corrected_pickup.dt.dayofweek
)


# ----------------------------------------------------------
# E2.6 — Compare pickup month
# ----------------------------------------------------------

feature_impact["Original_Pickup_Month"] = (
    original_pickup.dt.month
)

feature_impact["Corrected_Pickup_Month"] = (
    corrected_pickup.dt.month
)


# ----------------------------------------------------------
# E2.7 — Compare weekend indicator
# ----------------------------------------------------------

feature_impact["Original_Is_Weekend"] = (
    original_pickup.dt.dayofweek.ge(5).astype(int)
)

feature_impact["Corrected_Is_Weekend"] = (
    corrected_pickup.dt.dayofweek.ge(5).astype(int)
)


# ----------------------------------------------------------
# E2.8 — Compare hours until deadline
# ----------------------------------------------------------

feature_impact["Original_Hours_Until_Deadline"] = (
    (deadline - original_pickup)
    .dt.total_seconds() / 3600
)

feature_impact["Corrected_Hours_Until_Deadline"] = (
    (deadline - corrected_pickup)
    .dt.total_seconds() / 3600
)

original_negative_hours = (
    feature_impact["Original_Hours_Until_Deadline"]
    .lt(0)
)

corrected_negative_hours = (
    feature_impact["Corrected_Hours_Until_Deadline"]
    .lt(0)
)


# ----------------------------------------------------------
# E2.9 — Summarise affected predictors
# ----------------------------------------------------------

timestamp_features = [
    "Pickup_Hour",
    "Pickup_DayOfWeek",
    "Pickup_Month",
    "Is_Weekend",
    "Hours_Until_Deadline"
]

impact_rows = []

for feature in timestamp_features:

    original_column = f"Original_{feature}"
    corrected_column = f"Corrected_{feature}"

    changed = feature_impact[
        original_column
    ].ne(
        feature_impact[corrected_column]
    )

    feature_impact[f"{feature}_Changed"] = changed

    impact_rows.append({
        "Feature": feature,
        "Records_Compared": len(feature_impact),
        "Changed_Values": int(changed.sum()),
        "Unchanged_Values": int((~changed).sum()),
        "Percentage_Changed": round(
            changed.mean() * 100, 2
        ),
        "Corrected_Value_Approved_For_Modelling": "No",
        "Scoring_Time_Availability": "Pending",
        "Decision": "Retrospective comparison only"
    })

feature_impact_summary = pd.DataFrame(
    impact_rows
)


# ----------------------------------------------------------
# E2.10 — Identify records requiring review
# ----------------------------------------------------------

feature_impact["Original_Deadline_Hours_Invalid"] = (
    original_negative_hours
)

feature_impact["Corrected_Deadline_Hours_Invalid"] = (
    corrected_negative_hours
)

feature_impact["Retrospective_Review_Required"] = (
    feature_impact["Pickup_Timestamp_Changed"]
    | original_negative_hours
)

feature_impact["Corrected_Predictor_Use_Authorised"] = (
    False
)


# ----------------------------------------------------------
# E2.11 — Generate population impact summary
# ----------------------------------------------------------

impact_population_summary = pd.DataFrame([

    ("Shipments_Compared", len(feature_impact)),

    ("Pickup_Timestamps_Changed",
     int(feature_impact[
         "Pickup_Timestamp_Changed"
     ].sum())),

    ("Original_Negative_Deadline_Hours",
     int(original_negative_hours.sum())),

    ("Corrected_Negative_Deadline_Hours",
     int(corrected_negative_hours.sum())),

    ("On_Time_Shipments",
     int(feature_impact["Late_Delivery"]
         .astype(int).eq(0).sum())),

    ("Late_Shipments",
     int(feature_impact["Late_Delivery"]
         .astype(int).eq(1).sum())),

    ("Timestamp_Dependent_Features",
     len(timestamp_features)),

    ("Records_Requiring_Retrospective_Review",
     int(feature_impact[
         "Retrospective_Review_Required"
     ].sum())),

    ("Corrected_Predictor_Values_Authorised", 0),

    ("Historical_Labels_Modified", 0),

    ("Models_Trained", 0)

], columns=["Metric", "Value"])


# ----------------------------------------------------------
# E2.12 — Validate feature impact assessment
# ----------------------------------------------------------

impact_checks = {

    "Twelve_Shipments_Compared":
        len(feature_impact) == 12,

    "Shipment_IDs_Unique":
        feature_impact["Shipment_ID"].is_unique,

    "Original_Pickup_Timestamps_Parsed":
        original_pickup.notna().all(),

    "Corrected_Pickup_Timestamps_Parsed":
        corrected_pickup.notna().all(),

    "Deadline_Timestamps_Parsed":
        deadline.notna().all(),

    "Twelve_Pickup_Timestamps_Changed":
        feature_impact[
            "Pickup_Timestamp_Changed"
        ].all(),

    "Five_Original_Negative_Deadline_Hours":
        int(original_negative_hours.sum()) == 5,

    "No_Corrected_Negative_Deadline_Hours":
        not corrected_negative_hours.any(),

    "Five_Timestamp_Dependent_Features_Reviewed":
        len(feature_impact_summary) == 5,

    "Feature_Comparison_Counts_Reconcile":
        (
            feature_impact_summary["Changed_Values"]
            + feature_impact_summary["Unchanged_Values"]
        ).eq(12).all(),

    "No_Corrected_Predictors_Authorised":
        not feature_impact[
            "Corrected_Predictor_Use_Authorised"
        ].any(),

    "Historical_Population_Preserved":
        len(ds) == 8646,

    "Historical_Target_Counts_Preserved":
        (
            pd.to_numeric(ds["Late_Delivery"])
            .eq(1).sum() == 1549
        )
        and
        (
            pd.to_numeric(ds["Late_Delivery"])
            .eq(0).sum() == 7097
        )
}

impact_results = pd.DataFrame([

    {
        "Validation_Check": name,
        "Result": "PASS" if passed else "FAIL"
    }

    for name, passed in impact_checks.items()
])


# ----------------------------------------------------------
# E2.13 — Export reports
# ----------------------------------------------------------

feature_impact_summary.to_csv(
    REPORTS_DIR /
    "stage12a_feature_impact_summary.csv",
    index=False
)

impact_population_summary.to_csv(
    REPORTS_DIR /
    "stage12a_feature_impact_population.csv",
    index=False
)

impact_results.to_csv(
    REPORTS_DIR /
    "stage12a_feature_impact_checks.csv",
    index=False
)

feature_impact.to_csv(
    REPORTS_DIR /
    "stage12a_feature_impact_shipment_audit.csv",
    index=False
)


# ----------------------------------------------------------
# E2.14 — Display final results
# ----------------------------------------------------------

print("\nFEATURE IMPACT SUMMARY")
print(feature_impact_summary.to_string(index=False))

print("\nPOPULATION IMPACT SUMMARY")
print(impact_population_summary.to_string(index=False))

print("\nFEATURE IMPACT VALIDATION")
print(impact_results.to_string(index=False))

impact_passed = int(
    impact_results["Result"].eq("PASS").sum()
)

print(
    f"\nFeature impact checks passed: "
    f"{impact_passed}/{len(impact_results)}"
)

if not impact_results["Result"].eq("PASS").all():
    raise ValueError(
        "Feature impact discrepancies require investigation."
    )

print("\nPART E2 COMPLETED")
print("Corrected predictors authorised: No")
print("Stage 11 predictors modified: No")
print("Historical labels modified: No")
print("Model trained: No")
print("Formal dataset approval: Pending")


# ============================================================
# PART F: FINAL RECONCILIATION AND GOVERNANCE REVIEW
# ============================================================

from pathlib import Path
import pandas as pd

print("\n" + "=" * 70)
print("PART F: FINAL RECONCILIATION AND GOVERNANCE REVIEW")
print("=" * 70)

final_reports_dir = Path(__file__).resolve().parents[1] / "reports"

# ------------------------------------------------------------
# F1. Consolidate previous validation results
# ------------------------------------------------------------

validation_files = {
    "Initial_Validation":
        "stage12a_initial_validation_checks.csv",

    "Timestamp_Comparison":
        "stage12a_timestamp_comparison_summary.csv",

    "Eligibility_Validation":
        "stage12a_eligibility_validation_checks.csv",

    "Feature_Impact":
        "stage12a_feature_impact_checks.csv"
}

consolidated_records = []

for validation_stage, filename in validation_files.items():

    report_path = final_reports_dir / filename

    if not report_path.exists():
        raise FileNotFoundError(report_path)

    report = pd.read_csv(report_path)

    results = (
        report["Result"]
        .astype("string")
        .str.strip()
        .str.upper()
    )

    total = len(report)
    passed = int(results.eq("PASS").sum())
    failed = total - passed

    consolidated_records.append({
        "Validation_Stage": validation_stage,
        "Total_Checks": total,
        "Passed_Checks": passed,
        "Failed_Checks": failed,
        "Status": "PASS" if total > 0 and failed == 0 else "FAIL"
    })

final_validation = pd.DataFrame(consolidated_records)

total_checks = int(final_validation["Total_Checks"].sum())
total_passed = int(final_validation["Passed_Checks"].sum())
total_failed = int(final_validation["Failed_Checks"].sum())

final_validation.to_csv(
    final_reports_dir / "stage12a_final_validation_summary.csv",
    index=False
)

print("\nCONSOLIDATED VALIDATION RESULTS")
print(final_validation.to_string(index=False))

print(f"\nTotal checks: {total_checks}")
print(f"Passed checks: {total_passed}")
print(f"Failed checks: {total_failed}")

if total_failed != 0 or total_checks != 46:
    raise ValueError(
        "Final validation counts require investigation."
    )


# ------------------------------------------------------------
# F2. Verify final feature impact counts
# ------------------------------------------------------------

final_feature_impact = pd.read_csv(
    final_reports_dir / "stage12a_feature_impact_summary.csv"
)

expected_changes = {
    "Pickup_Hour": 12,
    "Pickup_DayOfWeek": 12,
    "Pickup_Month": 0,
    "Is_Weekend": 9,
    "Hours_Until_Deadline": 12
}

observed_changes = (
    final_feature_impact
    .set_index("Feature")["Changed_Values"]
    .to_dict()
)

if (
    len(final_feature_impact) != 5
    or observed_changes != expected_changes
):
    raise ValueError("Feature impact counts do not reconcile.")

if not final_feature_impact["Records_Compared"].eq(12).all():
    raise ValueError("Unexpected feature comparison population.")

if not (
    final_feature_impact["Changed_Values"]
    + final_feature_impact["Unchanged_Values"]
).eq(final_feature_impact["Records_Compared"]).all():
    raise ValueError("Feature comparison totals do not reconcile.")

total_compared = int(
    final_feature_impact["Records_Compared"].sum()
)

total_changed = int(
    final_feature_impact["Changed_Values"].sum()
)

total_unchanged = int(
    final_feature_impact["Unchanged_Values"].sum()
)

print("\nFINAL FEATURE IMPACT")
print(f"Feature values compared: {total_compared}")
print(f"Feature values changed: {total_changed}")
print(f"Feature values unchanged: {total_unchanged}")
print(f"Change rate: {total_changed / total_compared:.2%}")


# ------------------------------------------------------------
# F3. Final governance decision register
# ------------------------------------------------------------

governance_decisions = [
    (
        "DA_DS_Timestamp_Reconciliation",
        "Technically_Reconciled",
        "12 shipment corrections compared successfully"
    ),
    (
        "Historical_Eligibility_Reconciliation",
        "Technically_Reconciled",
        "Five recovered late shipments already included"
    ),
    (
        "Historical_Outcome_Reconciliation",
        "Technically_Reconciled",
        "Seven on-time and five late outcomes matched"
    ),
    (
        "Historical_Label_Revision",
        "Not_Required_For_These_12",
        "Retain existing Stage 9D historical labels"
    ),
    (
        "Retrospective_Feature_Impact",
        "Assessed",
        "45 of 60 compared feature values changed"
    ),
    (
        "Corrected_Predictor_Adoption",
        "Pending_Approval",
        "Require evidence of availability at pickup"
    ),
    (
        "Stage11_Provisional_Dataset",
        "Retain_Unchanged",
        "Do not apply retrospective predictor corrections"
    ),
    (
        "Historical_Scoring_Time_Availability",
        "Pending",
        "Validate original predictor availability at pickup"
    ),
    (
        "Authoritative_Cleaned_Dataset",
        "Pending",
        "Obtain formal DA dataset confirmation"
    ),
    (
        "Remaining_Timestamp_Exceptions",
        "Pending",
        "Confirm outstanding ambiguous timestamp resolutions"
    ),
    (
        "Numerical_Outlier_Validation",
        "Pending",
        "Confirm extreme weights and parcel counts"
    ),
    (
        "Timezone_And_DST_Validation",
        "Pending",
        "Confirm operational timestamp conventions"
    ),
    (
        "Chronological_Label_Availability",
        "Pending",
        "Confirm outcome availability at partition boundaries"
    ),
    (
        "Completed_Shipment_Selection_Bias",
        "Pending",
        "Assess applicability to operational scoring population"
    ),
    (
        "Formal_Dataset_Approval",
        "Pending",
        "Obtain documented approval before model fitting"
    ),
    (
        "Baseline_Model_Training",
        "Not_Authorised",
        "No model fitting until required approvals"
    )
]

final_governance = pd.DataFrame(
    governance_decisions,
    columns=[
        "Governance_Item",
        "Status",
        "Decision_Or_Required_Action"
    ]
)

final_governance.to_csv(
    final_reports_dir / "stage12a_final_governance_register.csv",
    index=False
)

print("\nFINAL GOVERNANCE REGISTER")
print(final_governance.to_string(index=False))

print("\nPART F COMPLETED")
print("Technical reconciliation: Completed")
print("Formal dataset approval: Pending")
print("Corrected predictor adoption: Not authorised")
print("Model training: Not authorised")



