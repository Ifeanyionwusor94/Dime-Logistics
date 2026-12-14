
from pathlib import Path
import pandas as pd


# ==========================================
# 1. PROJECT PATHS
# ==========================================

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
REPORT_DIR = ROOT / "reports"

REPORT_DIR.mkdir(parents=True, exist_ok=True)


# ==========================================
# 2. LOAD SHIPMENT DATA
# ==========================================

raw = pd.read_csv(RAW_DIR / "Shipments.csv")

df = raw.drop_duplicates().copy()

print("\nPREDICTION TARGET INVESTIGATION")
print("=" * 60)

print("Original records:", len(raw))
print("Exact duplicates excluded:", len(raw) - len(df))
print("Records after deduplication:", len(df))


# ==========================================
# 3. CONVERT DATE VARIABLES
# ==========================================

pickup = pd.to_datetime(
    df["Pickup_DateTime"],
    errors="coerce"
)

promised = pd.to_datetime(
    df["Promised_Delivery_Date"],
    errors="coerce"
)

actual = pd.to_datetime(
    df["Delivery_DateTime"],
    errors="coerce"
)


# ==========================================
# 4. IDENTIFY DATA QUALITY ISSUES
# ==========================================

delivered = df["Delivery_Status"].eq("Delivered")

missing_pickup = pickup.isna()
missing_promised = promised.isna()
missing_actual = actual.isna()

delivery_before_pickup = actual < pickup

promised_before_pickup = (
    promised.dt.normalize()
    < pickup.dt.normalize()
)

print("\nDATE VALIDATION")

print("Missing or invalid pickup dates:",
      missing_pickup.sum())

print("Missing or invalid promised dates:",
      missing_promised.sum())

print("Delivered records without valid delivery dates:",
      (delivered & missing_actual).sum())

print("Delivery before pickup:",
      delivery_before_pickup.sum())

print("Promised date before pickup:",
      promised_before_pickup.sum())

print("Earliest pickup:", pickup.min())
print("Latest pickup:", pickup.max())


# ==========================================
# 5. DEFINE MODELLING ELIGIBILITY
# ==========================================

eligible = (
    delivered
    & pickup.notna()
    & promised.notna()
    & actual.notna()
    & (actual >= pickup)
    & (
        promised.dt.normalize()
        >= pickup.dt.normalize()
    )
)

df["Eligible_For_Modelling"] = eligible


# ==========================================
# 6. CREATE BINARY PREDICTION TARGET
# ==========================================

df["Late_Delivery"] = pd.Series(
    pd.NA,
    index=df.index,
    dtype="Int64"
)

df.loc[eligible, "Late_Delivery"] = (
    actual.loc[eligible].dt.normalize()
    > promised.loc[eligible].dt.normalize()
).astype(int)

on_time = int(df["Late_Delivery"].eq(0).sum())
late = int(df["Late_Delivery"].eq(1).sum())

eligible_count = int(eligible.sum())
excluded_count = int((~eligible).sum())

late_percentage = (
    round(late / eligible_count * 100, 2)
    if eligible_count > 0 else None
)


# ==========================================
# 7. RECORD EXCLUSION REASONS
# ==========================================

flags = pd.DataFrame({
    "Not_Delivered": ~delivered,
    "Missing_or_Invalid_Pickup": missing_pickup,
    "Missing_or_Invalid_Promised": missing_promised,
    "Missing_or_Invalid_Actual": missing_actual,
    "Delivery_Before_Pickup": delivery_before_pickup,
    "Promised_Before_Pickup": promised_before_pickup
})

df["Exclusion_Reasons"] = flags.apply(
    lambda row: "; ".join(
        row.index[row].tolist()
    ),
    axis=1
)

exceptions = df.loc[
    ~eligible,
    [
        "Shipment_ID",
        "Pickup_DateTime",
        "Promised_Delivery_Date",
        "Delivery_DateTime",
        "Delivery_Status",
        "Exclusion_Reasons"
    ]
].copy()


# ==========================================
# 8. GENERATE SUMMARY REPORT
# ==========================================

summary = pd.DataFrame({
    "Metric": [
        "Original_Records",
        "Exact_Duplicates_Excluded",
        "Records_After_Deduplication",
        "Eligible_Records",
        "Excluded_Records",
        "On_Time_Records",
        "Late_Records",
        "Late_Delivery_Percentage",
        "Missing_or_Invalid_Pickup",
        "Missing_or_Invalid_Promised",
        "Delivered_Without_Valid_Actual_Date",
        "Delivery_Before_Pickup",
        "Promised_Before_Pickup",
        "Unique_Eligible_Shipment_IDs"
    ],
    "Value": [
        len(raw),
        len(raw) - len(df),
        len(df),
        eligible_count,
        excluded_count,
        on_time,
        late,
        late_percentage,
        missing_pickup.sum(),
        missing_promised.sum(),
        (delivered & missing_actual).sum(),
        delivery_before_pickup.sum(),
        promised_before_pickup.sum(),
        df.loc[eligible, "Shipment_ID"].nunique()
    ]
})


# ==========================================
# 9. VALIDATE RESULTS
# ==========================================

assert eligible_count + excluded_count == len(df)

assert on_time + late == eligible_count

assert df.loc[
    ~eligible, "Late_Delivery"
].isna().all()


# ==========================================
# 10. EXPORT INVESTIGATION REPORTS
# ==========================================

summary_file = (
    REPORT_DIR / "prediction_target_summary.csv"
)

exception_file = (
    REPORT_DIR / "prediction_target_exceptions.csv"
)

summary.to_csv(summary_file, index=False)

exceptions.to_csv(exception_file, index=False)


# ==========================================
# 11. DISPLAY FINAL RESULTS
# ==========================================

print("\nPREDICTION TARGET SUMMARY")
print("=" * 60)

print(summary.to_string(index=False))

print("\nEXCLUSION FLAG COUNTS")
print(flags.loc[~eligible].sum().to_string())

print("\nREPORTS GENERATED")
print("Summary report:", summary_file)
print("Exception report:", exception_file)

print("\nNo original records have been modified.")
print("Target definition is provisional.")
print("Scoring point requires business approval.")
print("Shipment-level uniqueness requires validation.")
print("No model has been trained.")
