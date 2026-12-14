from pathlib import Path
import pandas as pd
def parse_timestamp(series):

    s = series.astype("string").str.strip()

    parsed = pd.Series(
        pd.NaT,
        index=s.index,
        dtype="datetime64[ns]"
    )

    formats =[
    "%Y-%m-%dT%H:%M:%S",
    "%Y-%m-%dT%H:%M",
    "%Y-%m-%d %H:%M:%S",
    "%Y-%m-%d %H:%M",
    "%Y-%m-%d",
    "%Y.%m.%d %H:%M:%S",
    "%Y.%m.%d %H:%M",
    "%Y.%m.%d",
    "%d/%m/%Y %H:%M:%S",
    "%d/%m/%Y %H:%M",
    "%d/%m/%Y",
    "%b %d, %Y %I:%M %p",
    "%B %d, %Y %I:%M %p"
]

    for fmt in formats:

        remaining = parsed.isna() & s.notna()

        parsed.loc[remaining] = pd.to_datetime(
            s.loc[remaining],
            format=fmt,
            errors="coerce"
        )

    return parsed


# ==========================================
# 1. PROJECT PATHS AND BUSINESS RULES
# ==========================================

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
REPORT_DIR = ROOT / "reports"

REPORT_DIR.mkdir(parents=True, exist_ok=True)

CUTOFF = pd.Timestamp("2026-09-30 23:59:59")
DEADLINE_HOUR = 18

print("\nSTAGE 9B: REVISED PREDICTION TARGET")
print("=" * 65)
print("Observation cutoff:", CUTOFF)
print("Promised deadline: 18:00")
print("Grace period: None")
print("Time convention: Provisional common reporting clock")


# ==========================================
# 2. LOAD DATASETS
# ==========================================

raw_shipments = pd.read_csv(
    RAW_DIR / "Shipments.csv",
    dtype={"Shipment_ID": "string"}
)

raw_scans = pd.read_csv(
    RAW_DIR / "Scan_Events.csv",
    dtype={"Shipment_ID": "string"}
)

df = raw_shipments.drop_duplicates().copy()
scans = raw_scans.drop_duplicates().copy()

print("\nSOURCE DATA")
print("Original shipments:", len(raw_shipments))
print("Deduplicated shipments:", len(df))
print("Original scan events:", len(raw_scans))
print("Deduplicated scan events:", len(scans))


# ==========================================
# 3. VALIDATE SHIPMENT IDENTIFIERS
# ==========================================

missing_id = (
    df["Shipment_ID"].isna()
    | df["Shipment_ID"].str.strip().eq("").fillna(False)
)

conflicting_id = (
    df["Shipment_ID"].duplicated(keep=False)
    & ~missing_id
)

valid_id = ~missing_id & ~conflicting_id

print("\nIDENTIFIER VALIDATION")
print("Missing shipment IDs:", missing_id.sum())
print("Conflicting shipment rows:", conflicting_id.sum())


# ==========================================
# 4. PARSE TIMESTAMP VARIABLES
# ==========================================

df["Parsed_Pickup"] = parse_timestamp(
    df["Pickup_DateTime"]
)

df["Parsed_Promised"] = parse_timestamp(
    df["Promised_Delivery_Date"]
)

df["Parsed_Actual"] = parse_timestamp(
    df["Delivery_DateTime"]
)

df["Promised_Deadline"] = (
    df["Parsed_Promised"].dt.normalize()
    + pd.Timedelta(hours=DEADLINE_HOUR)
)

scans["Parsed_Event_Time"] = parse_timestamp(
    scans["Event_DateTime"]
)

print("\nEXPLICIT TIMESTAMP VALIDATION")

print(
    "Unparsed pickup:",
    df["Parsed_Pickup"].isna().sum()
)

print(
    "Unparsed promised:",
    df["Parsed_Promised"].isna().sum()
)

print(
    "Unparsed actual:",
    df["Parsed_Actual"].isna().sum()
)

print(
    "Unparsed scan events:",
    scans["Parsed_Event_Time"].isna().sum()
)
pickup = df["Parsed_Pickup"]

deadline = df["Promised_Deadline"]

actual = df["Parsed_Actual"]

delivered = (
    df["Delivery_Status"]
    .astype("string")
    .str.strip()
    .str.lower()
    .eq("delivered")
    .fillna(False)
)

# ==========================================
# 5. VALIDATE ORIGINAL DELIVERY TIMESTAMPS
# ==========================================

valid_actual = (
    delivered
    & pickup.notna()
    & actual.notna()
    & actual.ge(pickup)
    & actual.le(CUTOFF)
)

df["Resolved_Actual"] = actual.where(valid_actual)

df["Actual_Source"] = "Unresolved"

df.loc[
    valid_actual,
    "Actual_Source"
] = "Original_Delivery_DateTime"


# ==========================================
# 6. INVESTIGATE DELIVERED SCAN FALLBACK
# ==========================================

print("\nSCAN EVENT CATEGORIES")

print(
    scans["Event_Type"]
    .value_counts(dropna=False)
    .to_string()
)

scans["Normalised_Event_Type"] = (
    scans["Event_Type"]
    .astype("string")
    .str.strip()
    .str.lower()
)

delivery_scans = scans.loc[
    scans["Normalised_Event_Type"].eq("delivered")
    & scans["Parsed_Event_Time"].notna()
    & scans["Parsed_Event_Time"].le(CUTOFF)
].copy()

# Exclude conflicting event identifiers.

conflicting_event = scans["Event_ID"].duplicated(
    keep=False
)

bad_event_ids = scans.loc[
    conflicting_event,
    "Event_ID"
]

delivery_scans = delivery_scans.loc[
    delivery_scans["Event_ID"].notna()
    & ~delivery_scans["Event_ID"].isin(bad_event_ids)
].copy()

fallback_candidates = df.loc[
    delivered
    & valid_id
    & pickup.notna()
    & ~valid_actual,
    ["Shipment_ID", "Parsed_Pickup"]
]

fallback = fallback_candidates.merge(
    delivery_scans[
        ["Shipment_ID", "Parsed_Event_Time"]
    ],
    on="Shipment_ID",
    how="inner"
)

fallback = fallback.loc[
    fallback["Parsed_Event_Time"]
    .ge(fallback["Parsed_Pickup"])
].copy()

# Multiple distinct delivery times require review.

fallback_counts = fallback.groupby(
    "Shipment_ID"
)["Parsed_Event_Time"].nunique()

ambiguous_ids = fallback_counts[
    fallback_counts > 1
].index

reliable_fallback = fallback.loc[
    ~fallback["Shipment_ID"].isin(ambiguous_ids)
]

fallback_lookup = reliable_fallback.groupby(
    "Shipment_ID"
)["Parsed_Event_Time"].first()

fallback_actual = df["Shipment_ID"].map(
    fallback_lookup
)

recovered = (
    delivered
    & valid_id
    & ~valid_actual
    & fallback_actual.notna()
)

df.loc[
    recovered,
    "Resolved_Actual"
] = fallback_actual.loc[recovered]

df.loc[
    recovered,
    "Actual_Source"
] = "Delivered_Scan_Provisional"

print("\nDELIVERY SCAN RECONCILIATION")
print("Delivered scan records:", len(delivery_scans))
print("Provisional recoveries:", recovered.sum())
print("Ambiguous fallback shipments:", len(ambiguous_ids))

if delivery_scans.empty:
    print(
        "WARNING: No usable Delivered scan events found."
    )
    print(
        "Confirm event terminology before approving fallback."
    )


# ==========================================
# 7. HISTORICAL MODELLING ELIGIBILITY
# ==========================================

resolved_actual = df["Resolved_Actual"]

eligible = (
    valid_id
    & delivered
    & pickup.notna()
    & deadline.notna()
    & pickup.le(CUTOFF)
    & deadline.ge(pickup)
    & resolved_actual.notna()
    & resolved_actual.ge(pickup)
    & resolved_actual.le(CUTOFF)
)

df["Eligible_For_Modelling"] = eligible


# ==========================================
# 8. CREATE REVISED PREDICTION TARGET
# ==========================================

df["Late_Delivery"] = pd.Series(
    pd.NA,
    index=df.index,
    dtype="Int64"
)

df.loc[eligible, "Late_Delivery"] = (
    resolved_actual.loc[eligible]
    > deadline.loc[eligible]
).astype(int)

df["Hours_Late"] = (
    resolved_actual - deadline
).dt.total_seconds() / 3600

df["Hours_Late"] = (
    df["Hours_Late"]
    .clip(lower=0)
    .where(eligible)
)

on_time = int(
    df["Late_Delivery"].eq(0).sum()
)

late = int(
    df["Late_Delivery"].eq(1).sum()
)

eligible_count = int(eligible.sum())
excluded_count = int((~eligible).sum())

late_percentage = (
    round(late / eligible_count * 100, 2)
    if eligible_count else None
)


# ==========================================
# 9. PROSPECTIVE SCORING INVESTIGATION
# ==========================================

# Extract status alone cannot establish historical
# open status at the observation cutoff.

status = (
    df["Delivery_Status"]
    .astype("string")
    .str.strip()
    .str.lower()
)

open_status = status.isin(["in transit"])

potential_open = (
    valid_id
    & open_status
    & pickup.notna()
    & pickup.le(CUTOFF)
    & deadline.notna()
    & deadline.ge(pickup)
)

terminal_scans = scans.loc[
    scans["Normalised_Event_Type"].isin([
        "delivered",
        "cancelled",
        "returned",
        "returned to sender"
    ])
    & scans["Parsed_Event_Time"].notna()
    & scans["Parsed_Event_Time"].le(CUTOFF)
]

known_terminal = df["Shipment_ID"].isin(
    terminal_scans["Shipment_ID"]
)

potential_not_due = (
    potential_open
    & deadline.ge(CUTOFF)
    & ~known_terminal
)

potential_overdue = (
    potential_open
    & deadline.lt(CUTOFF)
    & ~known_terminal
)

df["Prospective_Status"] = (
    "Not_Established"
)

df.loc[
    potential_not_due,
    "Prospective_Status"
] = "Potential_Open_Not_Yet_Due"

df.loc[
    potential_overdue,
    "Prospective_Status"
] = "Potential_Open_Overdue"

# These are provisional screening counts only.
# They are not verified as-of-cutoff populations.

prospective_summary = pd.DataFrame({
    "Metric": [
        "Potential_Open_Not_Yet_Due",
        "Potential_Open_Overdue",
        "Verified_As_Of_Scoring_Population"
    ],
    "Value": [
        int(potential_not_due.sum()),
        int(potential_overdue.sum()),
        "Not established"
    ]
})


# ==========================================
# 10. RECORD EXCLUSION REASONS
# ==========================================

flags = pd.DataFrame({
    "Missing_Shipment_ID": missing_id,
    "Conflicting_Shipment_ID": conflicting_id,
    "Not_Delivered": ~delivered,
    "Missing_or_Invalid_Pickup": pickup.isna(),
    "Missing_or_Invalid_Promise": deadline.isna(),
    "Pickup_After_Cutoff": pickup.gt(CUTOFF),
    "Deadline_Before_Pickup": deadline.lt(pickup),
    "Original_Actual_Before_Pickup": actual.lt(pickup),
    "Original_Actual_After_Cutoff": actual.gt(CUTOFF),
    "Ambiguous_Delivered_Scan": (
        df["Shipment_ID"].isin(ambiguous_ids)
    ),
    "Unresolved_Delivery_Outcome": (
        delivered & resolved_actual.isna()
    )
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
        "Actual_Source",
        "Exclusion_Reasons"
    ]
].copy()

exclusion_summary = (
    exceptions["Exclusion_Reasons"]
    .value_counts(dropna=False)
    .rename_axis("Exclusion_Reasons")
    .reset_index(name="Record_Count")
)


# ==========================================
# 11. GENERATE SUMMARY REPORTS
# ==========================================

summary = pd.DataFrame({
    "Metric": [
        "Original_Records",
        "Exact_Duplicates_Excluded",
        "Records_After_Deduplication",
        "Conflicting_Shipment_Rows",
        "Eligible_Records",
        "Excluded_Records",
        "On_Time_Records",
        "Late_Records",
        "Late_Delivery_Percentage",
        "Eligible_Original_Actual",
        "Eligible_Scan_Fallback",
        "Unique_Eligible_Shipment_IDs",
        "Observation_Cutoff",
        "Deadline_Hour",
        "Approval_Status"
    ],
    "Value": [
        len(raw_shipments),
        len(raw_shipments) - len(df),
        len(df),
        int(conflicting_id.sum()),
        eligible_count,
        excluded_count,
        on_time,
        late,
        late_percentage,
        int((eligible & valid_actual).sum()),
        int((eligible & recovered).sum()),
        df.loc[eligible, "Shipment_ID"].nunique(),
        str(CUTOFF),
        DEADLINE_HOUR,
        "Provisional"
    ]
})

scan_summary = pd.DataFrame({
    "Metric": [
        "Original_Scan_Records",
        "Exact_Scan_Duplicates_Excluded",
        "Usable_Delivered_Scans",
        "Provisional_Recoveries",
        "Eligible_Recovered_Shipments",
        "Ambiguous_Fallback_Shipments"
    ],
    "Value": [
        len(raw_scans),
        len(raw_scans) - len(scans),
        len(delivery_scans),
        int(recovered.sum()),
        int((eligible & recovered).sum()),
        len(ambiguous_ids)
    ]
})


# ==========================================
# 12. VALIDATE RESULTS
# ==========================================

assert eligible_count + excluded_count == len(df)

assert on_time + late == eligible_count

assert df.loc[
    eligible, "Shipment_ID"
].is_unique

assert df.loc[
    ~eligible, "Late_Delivery"
].isna().all()

assert resolved_actual.loc[
    eligible
].le(CUTOFF).all()

assert resolved_actual.loc[
    eligible
].ge(pickup.loc[eligible]).all()

assert exclusion_summary[
    "Record_Count"
].sum() == excluded_count

assert exceptions[
    "Exclusion_Reasons"
].ne("").all()

print("\nAll reconciliation checks passed.")


# ==========================================
# 13. EXPORT REVISED REPORTS
# ==========================================

reports = {
    "revised_prediction_target_summary.csv":
        summary,

    "revised_prediction_target_exceptions.csv":
        exceptions,

    "revised_exclusion_summary.csv":
        exclusion_summary,

    "delivery_scan_reconciliation.csv":
        scan_summary,

    "prospective_scoring_summary.csv":
        prospective_summary
}

for filename, report in reports.items():

    output_path = REPORT_DIR / filename

    report.to_csv(
        output_path,
        index=False
    )

    print("Generated:", output_path.name)


# ==========================================
# 14. DISPLAY FINAL RESULTS
# ==========================================

print("\nREVISED PREDICTION TARGET SUMMARY")
print("=" * 65)
print(summary.to_string(index=False))

print("\nDELIVERY SCAN SUMMARY")
print(scan_summary.to_string(index=False))

print("\nPROSPECTIVE SCORING SUMMARY")
print(prospective_summary.to_string(index=False))

print("\nEXCLUSION SUMMARY")
print(exclusion_summary.to_string(index=False))

print("\nIMPORTANT LIMITATIONS")
print("No original records have been modified.")
print("Original Stage 9 reports remain unchanged.")
print("Common reporting clock requires confirmation.")
print("Scan fallback requires DA validation.")
print("Original promise semantics require confirmation.")
print("Historical as-of open status is not established.")
print("Prediction target and scoring point are provisional.")
print("No predictive model has been trained.")