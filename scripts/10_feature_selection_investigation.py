
"""
Dime Logistics - Intercity Transit Project

Stage 10: Feature Selection and Feature Register

Purpose:
    Investigate available variables, data quality,
    scoring-point availability and data leakage risks.

Scoring point:
    Shipment pickup (provisional).

No original datasets are modified.
"""

from pathlib import Path
import pandas as pd


# ==================================================
# 1. PROJECT PATHS
# ==================================================

ROOT = Path(__file__).resolve().parents[1]

RAW_DIR = ROOT / "data" / "raw"
REPORT_DIR = ROOT / "reports"

REPORT_DIR.mkdir(parents=True, exist_ok=True)


# ==================================================
# 2. PRELIMINARY FEATURE CLASSIFICATION
# ==================================================

rules = {}


def register(dataset, columns, decision,
             availability, leakage, reason):

    for column in columns:

        rules[(dataset, column)] = {
            "Proposed_Decision": decision,
            "Availability_At_Pickup": availability,
            "Leakage_Risk": leakage,
            "Rationale": reason
        }


# SHIPMENTS

register(
    "Shipments",
    ["Lane_ID", "Origin_Hub_ID",
     "Destination_Hub_ID", "Service_Level",
     "Weight_kg", "Parcel_Count",
     "Promised_Transit_Days"],
    "Candidate",
    "Expected - verify",
    "Low - conditional",
    "Shipment characteristics expected at pickup."
)

register(
    "Shipments",
    ["Carrier_ID", "Driver_ID", "Customer_ID"],
    "Review",
    "Requires confirmation",
    "Potential",
    "Check assignment timing, cardinality and fairness."
)

register(
    "Shipments",
    ["Pickup_DateTime", "Promised_Delivery_Date"],
    "Transform",
    "Expected - verify",
    "Potential",
    "Derive temporal features using pickup-time values."
)

register(
    "Shipments",
    ["Shipment_ID"],
    "Identifier only",
    "Expected - verify",
    "Not applicable",
    "Record identification and controlled joining."
)

register(
    "Shipments",
    ["Delivery_DateTime", "Delivery_Status"],
    "Target only",
    "After pickup",
    "High",
    "Outcome information used for target construction."
)

register(
    "Shipments",
    ["Load_Batch_ID"],
    "Exclude",
    "Unconfirmed",
    "Potential",
    "Possible data ingestion or batch artefact."
)


# CARRIER MASTER

register(
    "Carrier_Master",
    ["Carrier_Type"],
    "Candidate",
    "Historical value required",
    "Low - conditional",
    "Carrier operational characteristics."
)

register(
    "Carrier_Master",
    ["Carrier_Name"],
    "Exclude",
    "Unconfirmed",
    "Potential",
    "Redundant descriptive identifier."
)


# CUSTOMER MASTER

register(
    "Customer_Master",
    ["Customer_Segment", "Account_Type"],
    "Review",
    "Historical value required",
    "Potential",
    "Assess customer patterns and fairness."
)

register(
    "Customer_Master",
    ["Onboarding_Date"],
    "Transform",
    "Historical value required",
    "Potential",
    "Derive customer tenure at pickup."
)

register(
    "Customer_Master",
    ["Home_Hub_ID"],
    "Review",
    "Historical value required",
    "Potential",
    "Customer location relationship."
)


# DRIVER MASTER

register(
    "Driver_Master",
    ["Years_Experience", "Home_Hub_ID",
     "Carrier_ID"],
    "Review",
    "Historical value required",
    "Potential",
    "Check historical accuracy and fairness."
)


# HUB MASTER

register(
    "Hub_Master",
    ["City", "Province", "Region",
     "Hub_Type", "Sort_Capacity_Per_Day"],
    "Candidate",
    "Historical value required",
    "Low - conditional",
    "Hub location and operational characteristics."
)

register(
    "Hub_Master",
    ["Opening_Year"],
    "Transform",
    "Historical value required",
    "Low - conditional",
    "Derive hub age at pickup."
)

register(
    "Hub_Master",
    ["Hub_Name"],
    "Exclude",
    "Unconfirmed",
    "Potential",
    "Redundant descriptive identifier."
)


# LANE MASTER

register(
    "Lane_Master",
    ["Distance_km", "Corridor",
     "Standard_Promised_Days",
     "Typical_Linehaul_Mode"],
    "Candidate",
    "Historical value required",
    "Low - conditional",
    "Route characteristics and transit expectations."
)

register(
    "Lane_Master",
    ["Origin_Hub_ID", "Destination_Hub_ID"],
    "Join only",
    "Historical value required",
    "Not applicable",
    "Validate lane and shipment relationships."
)


# HUB STAFFING WEEKLY

register(
    "Hub_Staffing_Weekly",
    ["Scheduled_Headcount"],
    "Conditional candidate",
    "Schedule published before pickup",
    "Potential",
    "Planned staffing known at scoring time."
)

register(
    "Hub_Staffing_Weekly",
    ["Actual_Avg_Headcount", "Overtime_Hours"],
    "Exclude current period",
    "May become known after pickup",
    "High",
    "Consider completed historical periods only."
)

register(
    "Hub_Staffing_Weekly",
    ["Week_Start"],
    "Join only",
    "Requires confirmation",
    "Potential",
    "Temporal alignment of staffing records."
)


# WEATHER DAILY

register(
    "Weather_Daily",
    ["Avg_Temp_C", "Snowfall_cm",
     "Max_Wind_kph", "Severe_Weather_Flag"],
    "Conditional candidate",
    "Prior observations or issued forecasts",
    "High if full pickup day used",
    "Use only weather available at scoring time."
)

register(
    "Weather_Daily",
    ["Weather_Date"],
    "Join only",
    "Requires confirmation",
    "Potential",
    "Temporal alignment of weather records."
)


# DELAY LOG

register(
    "Delay_Log",
    ["Delay_Reason", "Hours_Late_Recorded"],
    "Exclude",
    "Not established at pickup",
    "High",
    "Outcome-related information."
)


# SCAN EVENTS

register(
    "Scan_Events",
    ["Event_Type", "Event_DateTime", "Hub_ID"],
    "Conditional candidate",
    "Event known at or before pickup",
    "High if future events used",
    "Use only time-valid and available scan events."
)


# MASTER AND EVENT IDENTIFIERS

for dataset, columns in {
    "Carrier_Master": ["Carrier_ID"],
    "Customer_Master": ["Customer_ID"],
    "Driver_Master": ["Driver_ID"],
    "Hub_Master": ["Hub_ID"],
    "Lane_Master": ["Lane_ID"],
    "Hub_Staffing_Weekly": ["Hub_ID"],
    "Weather_Daily": ["Hub_ID"],
    "Delay_Log": ["Delay_ID", "Shipment_ID"],
    "Scan_Events": ["Event_ID", "Shipment_ID"]
}.items():

    register(
        dataset,
        columns,
        "Join only",
        "Requires confirmation",
        "Not applicable",
        "Identification or relationship validation."
    )


# ==================================================
# 3. INVESTIGATE ALL SOURCE COLUMNS
# ==================================================

records = []

files = sorted(RAW_DIR.glob("*.csv"))

if not files:
    raise FileNotFoundError(
        f"No CSV datasets found in {RAW_DIR}"
    )

print("=" * 60)
print("FEATURE SELECTION INVESTIGATION")
print("=" * 60)

for file in files:

    df = pd.read_csv(file)

    dataset = file.stem

    print(f"Investigating: {dataset}")

    for column in df.columns:

        series = df[column]

        missing = (
            series.isna()
            | series.astype("string")
                    .str.strip()
                    .eq("")
                    .fillna(False)
        )

        missing_count = int(missing.sum())

        unique_count = int(
            series[~missing].nunique()
        )

        missing_pct = (
            round(missing_count / len(df) * 100, 2)
            if len(df) else 0
        )

        rule = rules.get(
            (dataset, column),
            {
                "Proposed_Decision": "Review",
                "Availability_At_Pickup": "Unknown",
                "Leakage_Risk": "Unassessed",
                "Rationale": "Manual review required."
            }
        )

        records.append({
            "Source_Dataset": dataset,
            "Feature_Name": column,
            "Detected_Data_Type": str(series.dtype),
            "Total_Rows": len(df),
            "Missing_Values": missing_count,
            "Missing_Percentage": missing_pct,
            "Unique_Values": unique_count,
            **rule,
            "Approval_Status": "Pending"
        })


feature_register = pd.DataFrame(records)


# ==================================================
# 4. PROPOSED ENGINEERED FEATURES
# ==================================================

engineered_features = [
    (
        "Pickup_Hour",
        "Pickup_DateTime",
        "Extract hour of pickup."
    ),
    (
        "Pickup_DayOfWeek",
        "Pickup_DateTime",
        "Extract day of week."
    ),
    (
        "Pickup_Month",
        "Pickup_DateTime",
        "Extract calendar month."
    ),
    (
        "Is_Weekend",
        "Pickup_DateTime",
        "Flag Saturday or Sunday pickup."
    ),
    (
        "Weight_Per_Parcel",
        "Weight_kg, Parcel_Count",
        "Divide weight by positive parcel count."
    ),
    (
        "Days_Until_Deadline",
        "Promised_Delivery_Date, Pickup_DateTime",
        "Calculate calendar days until deadline."
    ),
    (
        "Customer_Tenure_Days",
        "Onboarding_Date, Pickup_DateTime",
        "Calculate customer tenure at pickup."
    ),
    (
        "Hub_Age_Years",
        "Opening_Year, Pickup_DateTime",
        "Calculate approximate hub age."
    )
]

engineered_register = pd.DataFrame(
    engineered_features,
    columns=[
        "Proposed_Feature",
        "Source_Columns",
        "Transformation"
    ]
)

engineered_register["Status"] = (
    "Proposed - not yet calculated"
)

engineered_register["Approval_Status"] = "Pending"


# ==================================================
# 5. GENERATE SUMMARY
# ==================================================

summary = (
    feature_register
    .groupby("Proposed_Decision")
    .size()
    .reset_index(name="Feature_Count")
)

print("\nFEATURE CLASSIFICATION SUMMARY")

print(summary.to_string(index=False))

print("\nTotal datasets investigated:", len(files))

print(
    "Total source columns investigated:",
    len(feature_register)
)

print(
    "Proposed engineered features:",
    len(engineered_register)
)


# ==================================================
# 6. SAVE REPORTS
# ==================================================

register_file = REPORT_DIR / "feature_register.csv"

summary_file = (
    REPORT_DIR / "feature_selection_summary.csv"
)

engineered_file = (
    REPORT_DIR / "engineered_feature_register.csv"
)

feature_register.to_csv(
    register_file, index=False
)

summary.to_csv(
    summary_file, index=False
)

engineered_register.to_csv(
    engineered_file, index=False
)


# ==================================================
# 7. FINAL STATUS
# ==================================================

print("\nREPORTS GENERATED")

print("Feature register:", register_file)

print("Feature summary:", summary_file)

print("Engineered features:", engineered_file)

print("\nNo original records have been modified.")

print("No datasets have been joined.")

print("Feature decisions are provisional.")

print("Scoring-point availability requires approval.")

print("No statistical feature selection performed.")

print("No predictive model has been trained.")
