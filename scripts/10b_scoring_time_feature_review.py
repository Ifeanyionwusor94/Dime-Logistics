
"""
Dime Logistics - Intercity Transit Project
Stage 10B: Revised Feature Selection and
Scoring-Time Availability Review

Purpose:
    Review feature availability at pickup.
    Identify temporal leakage risks.
    Prepare a provisional baseline feature allowlist.

No raw data modification.
No dataset joins.
No model training.
"""

from pathlib import Path
import pandas as pd


# =====================================================
# 1. PROJECT PATHS
# =====================================================

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "reports"

FEATURE_FILE = REPORTS / "feature_register.csv"
ENGINEERED_FILE = REPORTS / "engineered_feature_register.csv"
TARGET_FILE = REPORTS / "corrected_prediction_target_summary.csv"

print("=" * 70)
print("STAGE 10B: SCORING-TIME FEATURE REVIEW")
print("=" * 70)


# =====================================================
# 2. LOAD EXISTING EVIDENCE
# =====================================================

for path in [FEATURE_FILE, ENGINEERED_FILE, TARGET_FILE]:
    if not path.is_file():
        raise FileNotFoundError(f"Required file missing: {path}")

features = pd.read_csv(FEATURE_FILE)
engineered = pd.read_csv(ENGINEERED_FILE)
target = pd.read_csv(TARGET_FILE, dtype=str)

required_columns = {
    "Source_Dataset",
    "Feature_Name",
    "Proposed_Decision",
    "Availability_At_Pickup",
    "Leakage_Risk"
}

if not required_columns.issubset(features.columns):
    raise ValueError("Unexpected feature register structure.")

if features.duplicated(
    ["Source_Dataset", "Feature_Name"]
).any():
    raise ValueError("Duplicate source-feature combinations.")

if engineered["Proposed_Feature"].duplicated().any():
    raise ValueError("Duplicate engineered feature names.")

if target["Metric"].duplicated().any():
    raise ValueError("Duplicate target summary metrics.")

metrics = target.set_index("Metric")["Value"].to_dict()

expected = {
    "Unique_Shipments": 9004,
    "Eligible_Shipments": 8646,
    "Excluded_Shipments": 358,
    "On_Time": 7097,
    "Late": 1549,
    "Deadline_Hour": 18
}

for metric, value in expected.items():
    if int(metrics[metric]) != value:
        raise ValueError(f"Stage 9D mismatch: {metric}")

if metrics["Observation_Cutoff"] != "2026-09-30 23:59:59":
    raise ValueError("Observation cutoff mismatch.")

if len(features) != 63 or len(engineered) != 8:
    raise ValueError("Unexpected original register size.")

print("\nINPUT EVIDENCE")
print(f"Original source fields: {len(features)}")
print(f"Original engineered features: {len(engineered)}")
print(f"Eligible shipments: {metrics['Eligible_Shipments']}")
print(f"Late deliveries: {metrics['Late']}")
print(f"Late rate: {metrics['Late_Rate_Percent']}%")


# =====================================================
# 3. PROPOSED BASELINE SOURCE FEATURES
# =====================================================

baseline_source = {
    "Service_Level",
    "Weight_kg",
    "Parcel_Count",
    "Promised_Transit_Days"
}

join_keys = {
    "Lane_ID",
    "Origin_Hub_ID",
    "Destination_Hub_ID",
    "Customer_ID",
    "Carrier_ID",
    "Driver_ID",
    "Hub_ID",
    "Home_Hub_ID"
}


# =====================================================
# 4. SCORING-TIME DECISION RULES
# =====================================================

def review_feature(row):

    dataset = row["Source_Dataset"]
    feature = row["Feature_Name"]

    if dataset == "Delay_Log":
        return (
            "Exclude",
            "Not permitted at pickup",
            "High",
            "Outcome-related delay information."
        )

    if dataset == "Scan_Events":
        return (
            "Exclude initial baseline",
            "Event availability not established",
            "High",
            "Later scans and recovery evidence cannot "
            "be pickup predictors."
        )

    if dataset == "Shipments":

        if feature in {
            "Delivery_DateTime",
            "Delivery_Status"
        }:
            return (
                "Target or eligibility only",
                "Outcome information",
                "High",
                "Use for retrospective labels and "
                "eligibility, never as predictors."
            )

        if feature == "Shipment_ID":
            return (
                "Identifier only",
                "Expected at pickup",
                "Not applicable",
                "Retain for uniqueness and traceability."
            )

        if feature == "Load_Batch_ID":
            return (
                "Exclude initial baseline",
                "Availability unconfirmed",
                "Potential",
                "May encode extraction or processing "
                "artifacts."
            )

        if feature in baseline_source:
            return (
                "Baseline candidate",
                "Requires pickup-time confirmation",
                "Conditional",
                "Use original values demonstrably "
                "available at pickup."
            )

        if feature in {
            "Pickup_DateTime",
            "Promised_Delivery_Date"
        }:
            return (
                "Transform only",
                "Original scoring-time value required",
                "Conditional",
                "Derive time features without using "
                "retrospective corrections unavailable "
                "at scoring."
            )

        if feature in join_keys:
            return (
                "Join only",
                "Assignment timing requires confirmation",
                "Potential",
                "Retain for controlled joins; not a "
                "direct initial baseline predictor."
            )

    if feature in join_keys:
        return (
            "Join only",
            "Historical relationship required",
            "Conditional",
            "Validate key uniqueness, relationships "
            "and historical applicability."
        )

    if dataset == "Weather_Daily":
        return (
            "Hold for temporal validation",
            "Publication time unverified",
            "High",
            "Full-day observed weather may include "
            "information after pickup."
        )

    if dataset == "Hub_Staffing_Weekly":

        if feature == "Scheduled_Headcount":
            return (
                "Conditional candidate",
                "Schedule publication time required",
                "Conditional",
                "Use only a schedule known at pickup."
            )

        return (
            "Hold for temporal validation",
            "Weekly availability unverified",
            "High",
            "Current-week actual staffing or overtime "
            "may contain future information."
        )

    if feature in {"Carrier_Name", "Hub_Name"}:
        return (
            "Exclude initial baseline",
            "Historical value unverified",
            "Potential",
            "Descriptive identifier; no initial "
            "baseline requirement."
        )

    if dataset in {
        "Carrier_Master",
        "Customer_Master",
        "Driver_Master",
        "Hub_Master",
        "Lane_Master"
    }:
        return (
            "Conditional candidate",
            "Historical value at pickup required",
            "Conditional",
            "Validate effective dates, join cardinality, "
            "availability and relevant fairness risks."
        )

    return (
        "Manual review",
        "Unknown",
        "Unknown",
        "No explicit scoring-time rule established."
    )


# =====================================================
# 5. REVISE SOURCE FEATURE REGISTER
# =====================================================

revised = features.copy()

decision_columns = [
    "Stage10B_Decision",
    "Stage10B_Availability",
    "Stage10B_Leakage_Risk",
    "Stage10B_Rationale"
]

revised[decision_columns] = revised.apply(
    review_feature,
    axis=1,
    result_type="expand"
)

revised["Stage10B_Approval"] = (
    "Pending data and feature validation"
)

revised["Scoring_Point"] = "Pickup"

revised["Specification_Version"] = "v1.3"

revised["Use_In_Model_Now"] = "No"


# =====================================================
# 6. REVIEW ENGINEERED FEATURES
# =====================================================

revised_engineered = engineered.copy()

revised_engineered["Stage10B_Decision"] = (
    "Conditional candidate"
)

revised_engineered["Stage10B_Requirement"] = (
    "Validate historical source availability."
)

pickup_features = {
    "Pickup_Hour",
    "Pickup_DayOfWeek",
    "Pickup_Month",
    "Is_Weekend"
}

pickup_mask = revised_engineered[
    "Proposed_Feature"
].isin(pickup_features)

revised_engineered.loc[
    pickup_mask, "Stage10B_Decision"
] = "Baseline candidate"

revised_engineered.loc[
    pickup_mask, "Stage10B_Requirement"
] = (
    "Use pickup timestamp genuinely available at scoring; "
    "do not silently use retrospective scan corrections."
)

weight_mask = (
    revised_engineered["Proposed_Feature"]
    == "Weight_Per_Parcel"
)

revised_engineered.loc[
    weight_mask, "Stage10B_Decision"
] = "Baseline candidate"

revised_engineered.loc[
    weight_mask, "Stage10B_Requirement"
] = (
    "Valid pickup-time weight and positive parcel count."
)

days_mask = (
    revised_engineered["Proposed_Feature"]
    == "Days_Until_Deadline"
)

revised_engineered.loc[
    days_mask, "Stage10B_Decision"
] = "Superseded for initial baseline"

revised_engineered.loc[
    days_mask, "Stage10B_Requirement"
] = (
    "Retain historical definition; prefer hours "
    "until the original 18:00 deadline."
)

# Add a more precise deadline feature.

new_feature = pd.DataFrame([{
    "Proposed_Feature": "Hours_Until_Deadline",
    "Source_Columns":
        "Promised_Delivery_Date, Pickup_DateTime",
    "Transformation":
        "(Original deadline at 18:00 - pickup) "
        "in total hours",
    "Status": "Proposed - not yet calculated",
    "Approval_Status": "Pending",
    "Stage10B_Decision": "Baseline candidate",
    "Stage10B_Requirement":
        "Original deadline and reliable pickup-time "
        "timestamp under the approved common clock."
}])

revised_engineered = pd.concat(
    [revised_engineered, new_feature],
    ignore_index=True
)

revised_engineered["Stage10B_Approval"] = (
    "Pending data and feature validation"
)

revised_engineered["Use_In_Model_Now"] = "No"


# =====================================================
# 7. CREATE PROVISIONAL BASELINE ALLOWLIST
# =====================================================

source_candidates = revised.loc[
    revised["Stage10B_Decision"] == "Baseline candidate",
    ["Source_Dataset", "Feature_Name", "Stage10B_Rationale"]
].copy()

source_candidates.columns = [
    "Source",
    "Feature",
    "Requirement"
]

engineered_candidates = revised_engineered.loc[
    revised_engineered["Stage10B_Decision"]
    == "Baseline candidate",
    ["Proposed_Feature", "Stage10B_Requirement"]
].copy()

engineered_candidates.columns = [
    "Feature",
    "Requirement"
]

engineered_candidates["Source"] = "Engineered"

allowlist = pd.concat(
    [source_candidates, engineered_candidates],
    ignore_index=True
)

allowlist["Feature_Type"] = "Numerical"

allowlist.loc[
    allowlist["Feature"] == "Service_Level",
    "Feature_Type"
] = "Categorical"

allowlist["Scoring_Point"] = "Pickup"

allowlist["Approval_Status"] = (
    "Provisional - not approved for fitting"
)


# =====================================================
# 8. VALIDATION CHECKS
# =====================================================

forbidden = {
    "Shipment_ID",
    "Delivery_DateTime",
    "Delivery_Status",
    "Delay_Reason",
    "Hours_Late_Recorded",
    "Late_Delivery",
    "Event_DateTime",
    "Actual_Avg_Headcount",
    "Overtime_Hours",
    "Load_Batch_ID"
}

checks = {
    "Original_63_Fields_Retained": len(revised) == 63,

    "Engineered_Register_9_Rows":
        len(revised_engineered) == 9,

    "Ten_Proposed_Baseline_Features":
        len(allowlist) == 10,

    "Unique_Baseline_Features":
        allowlist["Feature"].is_unique,

    "No_Forbidden_Features":
        not bool(
            set(allowlist["Feature"]) & forbidden
        ),

    "No_Unclassified_Source_Fields":
        not revised["Stage10B_Decision"]
        .eq("Manual review").any(),

    "Source_Features_Not_Approved_For_Fitting":
        revised["Use_In_Model_Now"].eq("No").all(),

    "Engineered_Features_Not_Approved_For_Fitting":
        revised_engineered["Use_In_Model_Now"]
        .eq("No").all(),

    "Stage9D_Population_Reconciles":
        int(metrics["Eligible_Shipments"])
        + int(metrics["Excluded_Shipments"])
        == int(metrics["Unique_Shipments"]),

    "Stage9D_Target_Reconciles":
        int(metrics["On_Time"])
        + int(metrics["Late"])
        == int(metrics["Eligible_Shipments"])
}

print("\nVALIDATION CHECKS")

for name, passed in checks.items():
    print(f"{name}: {'PASS' if passed else 'REVIEW'}")

if not all(checks.values()):
    raise RuntimeError(
        "Stage 10B checks require investigation. "
        "New reports have not been written."
    )


# =====================================================
# 9. SUMMARY AND REPORT EXPORT
# =====================================================

summary = (
    revised["Stage10B_Decision"]
    .value_counts()
    .rename_axis("Decision")
    .reset_index(name="Feature_Count")
)

summary["Register_Type"] = "Source"

engineered_summary = (
    revised_engineered["Stage10B_Decision"]
    .value_counts()
    .rename_axis("Decision")
    .reset_index(name="Feature_Count")
)

engineered_summary["Register_Type"] = "Engineered"

summary = pd.concat(
    [summary, engineered_summary],
    ignore_index=True
)

outputs = {
    "revised_feature_register.csv": revised,

    "revised_engineered_feature_register.csv":
        revised_engineered,

    "scoring_time_feature_summary.csv": summary,

    "baseline_feature_allowlist.csv": allowlist
}

print("\nFEATURE CLASSIFICATION SUMMARY")
print(summary.to_string(index=False))

print("\nPROPOSED BASELINE FEATURE ALLOWLIST")
print(
    allowlist[["Feature", "Feature_Type"]]
    .to_string(index=False)
)

print("\nREPORTS GENERATED")

for filename, dataframe in outputs.items():
    destination = REPORTS / filename
    dataframe.to_csv(destination, index=False)
    print(f"{filename}: {len(dataframe)} rows")


# =====================================================
# 10. FINAL STATUS
# =====================================================

print("\n" + "=" * 70)
print("STAGE 10B: FINAL STATUS")
print("=" * 70)

print(f"Checks passed: {sum(checks.values())}")
print(f"Checks requiring review: {len(checks) - sum(checks.values())}")
print(f"Source fields reviewed: {len(revised)}")
print(f"Engineered features reviewed: {len(revised_engineered)}")
print(f"Proposed baseline features: {len(allowlist)}")

print("Raw source records modified: No")
print("Dataset joins performed: No")
print("Engineered values calculated: No")
print("Model trained: No")
print("Feature approval: Pending")
print("Dataset approval: Pending")

print("\nSTAGE 10B REGISTER REVIEW COMPLETED")
print("PROVISIONAL - NOT APPROVED FOR MODEL FITTING")
print("=" * 70)
