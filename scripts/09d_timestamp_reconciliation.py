
"""
Stage 9D: Timestamp Reconciliation

Project: Dime Logistics - Group 5
Data Scientist: Ifeanyi Onwusor
Jira: G5ITP-31

References:
    Prediction Target and Scoring Point v1.2
    BA-DA-DS Technical Handoff v0.3
    KPI Definitions v0.13
    Business Rules v0.14

Purpose:
    Verify timestamp corrections using scan evidence.
    Reproduce the corrected historical prediction target.
    Preserve original records and correction lineage.

No raw data modification or model training.
"""

from pathlib import Path
from datetime import datetime
from functools import lru_cache
import hashlib
import re
import pandas as pd


# ============================================================
# 1. PROJECT CONFIGURATION
# ============================================================

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
REPORTS = ROOT / "reports"

REPORTS.mkdir(parents=True, exist_ok=True)

COHORT_START = pd.Timestamp("2026-01-01")
COHORT_END = pd.Timestamp("2026-10-01")
CUTOFF = pd.Timestamp("2026-09-30 23:59:59")
DEADLINE_HOUR = 18

EXPECTED_NEW_IDS = {
    "SH-0004917",
    "SH-0006820",
    "SH-0008929",
    "SH-0006450",
    "SH-0008670"
}

print("=" * 70)
print("STAGE 9D: TIMESTAMP RECONCILIATION")
print("=" * 70)


# ============================================================
# 2. LOAD AND DEDUPLICATE SOURCE DATA
# ============================================================

shipment_path = RAW / "Shipments.csv"
scan_path = RAW / "Scan_Events.csv"

for path in [shipment_path, scan_path]:
    if not path.exists():
        raise FileNotFoundError(path)


def file_hash(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


source_hashes = {
    path: file_hash(path)
    for path in [shipment_path, scan_path]
}

shipments_raw = pd.read_csv(
    shipment_path,
    dtype=str,
    keep_default_na=False
)

scans_raw = pd.read_csv(
    scan_path,
    dtype=str,
    keep_default_na=False
)

shipments = (
    shipments_raw.drop_duplicates()
    .copy()
    .reset_index(drop=True)
)

scans = (
    scans_raw.drop_duplicates()
    .copy()
    .reset_index(drop=True)
)

if shipments["Shipment_ID"].str.strip().eq("").any():
    raise ValueError("Missing Shipment_ID detected.")

if shipments["Shipment_ID"].duplicated().any():
    raise ValueError("Conflicting Shipment_ID records detected.")

if scans["Event_ID"].duplicated().any():
    raise ValueError("Conflicting Event_ID records detected.")

print("\nSOURCE DATA")
print(f"Original shipments: {len(shipments_raw)}")
print(f"Unique shipments: {len(shipments)}")
print(f"Original scans: {len(scans_raw)}")
print(f"Distinct scans: {len(scans)}")


# ============================================================
# 3. EXPLICIT TIMESTAMP PARSER
# ============================================================

ISO_FORMATS = [
    "%Y-%m-%d %H:%M:%S",
    "%Y-%m-%d %H:%M",
    "%Y-%m-%d %H:%M:%S.%f",
    "%Y-%m-%dT%H:%M:%S",
    "%Y-%m-%dT%H:%M",
    "%Y-%m-%dT%H:%M:%S.%f",
    "%Y-%m-%d"
]

DOTTED_FORMATS = [
    "%Y.%m.%d %H:%M:%S",
    "%Y.%m.%d %H:%M",
    "%Y.%m.%d"
]

NAMED_MONTH_FORMATS = [
    f"{date_format} {time_format}"
    for date_format in [
        "%d %b %Y",
        "%d %B %Y",
        "%b %d %Y",
        "%B %d %Y",
        "%b %d, %Y",
        "%B %d, %Y",
        "%d-%b-%Y"
    ]
    for time_format in [
        "%I:%M %p",
        "%I:%M:%S %p",
        "%H:%M",
        "%H:%M:%S"
    ]
]


def try_formats(value, formats):

    for fmt in formats:
        try:
            return pd.Timestamp(
                datetime.strptime(value, fmt)
            )
        except ValueError:
            continue

    return pd.NaT


@lru_cache(maxsize=None)
def parse_timestamp(value):

    value = str(value).strip()

    if value == "":
        return pd.NaT, "Missing", pd.NaT

    # Slash-separated dates:
    # evaluate both possible date interpretations.

    if re.match(
        r"^\d{1,2}/\d{1,2}/\d{4}(?:\s|$)",
        value
    ):

        suffixes = [
            " %H:%M:%S",
            " %H:%M",
            " %I:%M %p",
            " %I:%M:%S %p",
            ""
        ]

        day_first = try_formats(
            value,
            ["%d/%m/%Y" + s for s in suffixes]
        )

        month_first = try_formats(
            value,
            ["%m/%d/%Y" + s for s in suffixes]
        )

        day_valid = pd.notna(day_first)
        month_valid = pd.notna(month_first)

        if day_valid and month_valid:

            if day_first == month_first:
                return (
                    day_first,
                    "Equal_Day_Month",
                    pd.NaT
                )

            return (
                day_first,
                "Ambiguous_Slash",
                month_first
            )

        if day_valid:
            return day_first, "Day_First_Only", pd.NaT

        if month_valid:
            return month_first, "Month_First_Only", pd.NaT

        return pd.NaT, "Invalid_Slash", pd.NaT

    # ISO year-first timestamps

    parsed = try_formats(value, ISO_FORMATS)

    if pd.notna(parsed):
        return parsed, "ISO_Year_First", pd.NaT

    # Dotted year-first timestamps

    parsed = try_formats(value, DOTTED_FORMATS)

    if pd.notna(parsed):
        return parsed, "Dotted_Year_First", pd.NaT

    # Named-month timestamps

    parsed = try_formats(value, NAMED_MONTH_FORMATS)

    if pd.notna(parsed):
        return parsed, "Named_Month", pd.NaT

    return pd.NaT, "Unparsed", pd.NaT


def parse_column(df, source, prefix):

    parsed = pd.DataFrame(
        df[source].map(parse_timestamp).tolist(),
        index=df.index,
        columns=[
            prefix + "_Parsed",
            prefix + "_Format",
            prefix + "_Alternative"
        ]
    )

    df[parsed.columns] = parsed


# ============================================================
# 4. PARSE SHIPMENT AND SCAN TIMESTAMPS
# ============================================================

parse_column(
    shipments,
    "Pickup_DateTime",
    "Pickup"
)

parse_column(
    shipments,
    "Delivery_DateTime",
    "Actual"
)

parse_column(
    shipments,
    "Promised_Delivery_Date",
    "Promise"
)

parse_column(
    scans,
    "Event_DateTime",
    "Event"
)

scans["Event_Type_Normalised"] = (
    scans["Event_Type"]
    .str.strip()
    .str.lower()
)

shipments["Status_Normalised"] = (
    shipments["Delivery_Status"]
    .str.strip()
    .str.lower()
)

# Preserve timestamp-format classifications.

format_reports = []

for dataset, df, prefix in [
    ("Shipments_Pickup", shipments, "Pickup"),
    ("Shipments_Actual", shipments, "Actual"),
    ("Shipments_Promise", shipments, "Promise"),
    ("Scan_Events", scans, "Event")
]:

    counts = (
        df[prefix + "_Format"]
        .value_counts()
        .rename_axis("Timestamp_Format")
        .reset_index(name="Record_Count")
    )

    counts["Dataset"] = dataset
    format_reports.append(counts)

format_summary = pd.concat(
    format_reports,
    ignore_index=True
)

print("\nTIMESTAMP FORMAT CLASSIFICATION")
print(format_summary.to_string(index=False))


# ============================================================
# 5. PREPARE RELIABLE SCAN EVIDENCE
# ============================================================

# Do not silently accept genuinely ambiguous scan dates.

scans["Reliable_Event_Time"] = scans["Event_Parsed"].where(
    ~scans["Event_Format"].isin([
        "Ambiguous_Slash",
        "Invalid_Slash",
        "Unparsed",
        "Missing"
    ])
)

scan_groups = {
    key: group
    for key, group in scans.groupby("Shipment_ID")
}


def unique_reliable_event(shipment_id, event_type):

    group = scan_groups.get(shipment_id)

    if group is None:
        return pd.NaT

    events = group.loc[
        group["Event_Type_Normalised"].eq(event_type)
    ]

    # Conservative rule:
    # require exactly one matching event record,
    # with a reliable timestamp.

    if len(events) != 1:
        return pd.NaT

    return events.iloc[0]["Reliable_Event_Time"]


# ============================================================
# 6. CORROBORATE AMBIGUOUS PICKUP TIMESTAMPS
# ============================================================

shipments["Pickup_Resolved"] = shipments["Pickup_Parsed"]

shipments["Pickup_Resolution"] = "Original_Parsed"

ambiguous_pickups = shipments["Pickup_Format"].eq(
    "Ambiguous_Slash"
)

shipments.loc[
    ambiguous_pickups,
    "Pickup_Resolved"
] = pd.NaT

pickup_audit = []

for idx in shipments.index[ambiguous_pickups]:

    row = shipments.loc[idx]
    shipment_id = row["Shipment_ID"]

    scan_time = unique_reliable_event(
        shipment_id,
        "picked up"
    )

    resolution = "Unresolved"

    if pd.notna(scan_time):

        if scan_time == row["Pickup_Parsed"]:

            shipments.at[
                idx, "Pickup_Resolved"
            ] = scan_time

            resolution = "Day_First_Corroborated"

        elif scan_time == row["Pickup_Alternative"]:

            shipments.at[
                idx, "Pickup_Resolved"
            ] = scan_time

            resolution = "Month_First_Corroborated"

    shipments.at[
        idx, "Pickup_Resolution"
    ] = resolution

    pickup_audit.append({
        "Shipment_ID": shipment_id,
        "Original_Pickup": row["Pickup_DateTime"],
        "Day_First_Candidate": row["Pickup_Parsed"],
        "Month_First_Candidate": row["Pickup_Alternative"],
        "Picked_Up_Scan": scan_time,
        "Resolution": resolution
    })

pickup_audit = pd.DataFrame(
    pickup_audit,
    columns=[
        "Shipment_ID",
        "Original_Pickup",
        "Day_First_Candidate",
        "Month_First_Candidate",
        "Picked_Up_Scan",
        "Resolution"
    ]
)

print("\nAMBIGUOUS PICKUP INVESTIGATION")
print(pickup_audit.to_string(index=False))


# ============================================================
# 7. VERIFY AND CORRECT TIMESTAMP SWAPS
# ============================================================

shipments["Pickup_Corrected"] = (
    shipments["Pickup_Resolved"]
)

shipments["Actual_Corrected"] = (
    shipments["Actual_Parsed"].where(
        ~shipments["Actual_Format"].eq("Ambiguous_Slash")
    )
)

shipments["Actual_Source"] = "Original_Actual"

shipments.loc[
    shipments["Actual_Corrected"].isna(),
    "Actual_Source"
] = "Unresolved"

shipments["Swap_Verified"] = False

delivered = shipments["Status_Normalised"].eq(
    "delivered"
)

swap_candidates = (
    delivered
    & shipments["Pickup_Resolved"].notna()
    & shipments["Actual_Corrected"].notna()
    & (
        shipments["Actual_Corrected"]
        < shipments["Pickup_Resolved"]
    )
)

swap_audit = []

for idx in shipments.index[swap_candidates]:

    row = shipments.loc[idx]
    shipment_id = row["Shipment_ID"]

    pickup_scan = unique_reliable_event(
        shipment_id,
        "picked up"
    )

    delivery_scan = unique_reliable_event(
        shipment_id,
        "delivered"
    )

    verified = (
        pd.notna(pickup_scan)
        and pd.notna(delivery_scan)
        and pickup_scan == row["Actual_Corrected"]
        and delivery_scan == row["Pickup_Resolved"]
        and delivery_scan >= pickup_scan
        and delivery_scan <= CUTOFF
    )

    if verified:

        shipments.at[
            idx, "Pickup_Corrected"
        ] = pickup_scan

        shipments.at[
            idx, "Actual_Corrected"
        ] = delivery_scan

        shipments.at[
            idx, "Actual_Source"
        ] = "Verified_Timestamp_Swap"

        shipments.at[
            idx, "Swap_Verified"
        ] = True

    swap_audit.append({
        "Shipment_ID": shipment_id,
        "Original_Pickup": row["Pickup_DateTime"],
        "Original_Actual": row["Delivery_DateTime"],
        "Picked_Up_Scan": pickup_scan,
        "Delivered_Scan": delivery_scan,
        "Swap_Verified": verified,
        "Corrected_Pickup": shipments.at[
            idx, "Pickup_Corrected"
        ],
        "Corrected_Actual": shipments.at[
            idx, "Actual_Corrected"
        ]
    })

swap_audit = pd.DataFrame(
    swap_audit,
    columns=[
        "Shipment_ID",
        "Original_Pickup",
        "Original_Actual",
        "Picked_Up_Scan",
        "Delivered_Scan",
        "Swap_Verified",
        "Corrected_Pickup",
        "Corrected_Actual"
    ]
)

print("\nTIMESTAMP SWAP INVESTIGATION")
print(f"Swap candidates: {int(swap_candidates.sum())}")
print(f"Verified swaps: {int(shipments['Swap_Verified'].sum())}")


# ============================================================
# 8. RECOVER MISSING ACTUAL DELIVERY TIMESTAMPS
# ============================================================

missing_actual = (
    delivered
    & shipments["Actual_Format"].eq("Missing")
)

recovery_audit = []

for idx in shipments.index[missing_actual]:

    row = shipments.loc[idx]
    shipment_id = row["Shipment_ID"]

    delivery_scan = unique_reliable_event(
        shipment_id,
        "delivered"
    )

    pickup_time = row["Pickup_Corrected"]

    recovered = (
        pd.notna(delivery_scan)
        and pd.notna(pickup_time)
        and delivery_scan >= pickup_time
        and delivery_scan <= CUTOFF
    )

    if recovered:

        shipments.at[
            idx, "Actual_Corrected"
        ] = delivery_scan

        shipments.at[
            idx, "Actual_Source"
        ] = "Missing_Actual_Scan_Recovery"

    recovery_audit.append({
        "Shipment_ID": shipment_id,
        "Original_Actual": row["Delivery_DateTime"],
        "Corrected_Pickup": pickup_time,
        "Delivered_Scan": delivery_scan,
        "Recovery_Verified": recovered
    })

recovery_audit = pd.DataFrame(
    recovery_audit,
    columns=[
        "Shipment_ID",
        "Original_Actual",
        "Corrected_Pickup",
        "Delivered_Scan",
        "Recovery_Verified"
    ]
)

print("\nMISSING ACTUAL RECOVERY")
print(f"Delivered records missing actual: {int(missing_actual.sum())}")
print(
    "Verified missing actual recoveries:",
    int(recovery_audit["Recovery_Verified"].sum())
)


# ============================================================
# 9. CONSTRUCT ORIGINAL PROMISED DEADLINE
# ============================================================

valid_promise = shipments["Promise_Parsed"].where(
    ~shipments["Promise_Format"].eq("Ambiguous_Slash")
)

shipments["Deadline"] = (
    valid_promise.dt.normalize()
    + pd.Timedelta(hours=DEADLINE_HOUR)
)


# ============================================================
# 10. APPLY APPROVED ELIGIBILITY RULES
# ============================================================

pickup = shipments["Pickup_Corrected"]
actual = shipments["Actual_Corrected"]
deadline = shipments["Deadline"]

in_cohort = (
    pickup.ge(COHORT_START)
    & pickup.lt(COHORT_END)
)

# Separate transit eligibility from OTD eligibility.

transit_eligible = (
    delivered
    & in_cohort
    & pickup.notna()
    & actual.notna()
    & actual.ge(pickup)
    & actual.le(CUTOFF)
)

eligible = (
    transit_eligible
    & deadline.notna()
    & deadline.ge(pickup)
)

shipments["Transit_Eligible"] = transit_eligible
shipments["OTD_Eligible"] = eligible

shipments["Late_Delivery"] = pd.Series(
    pd.NA,
    index=shipments.index,
    dtype="Int64"
)

shipments.loc[
    eligible,
    "Late_Delivery"
] = (
    actual.loc[eligible]
    > deadline.loc[eligible]
).astype(int)

shipments["Transit_Hours"] = (
    (actual - pickup).dt.total_seconds() / 3600
).where(transit_eligible)

shipments["Late_Hours"] = (
    (actual - deadline).dt.total_seconds() / 3600
).clip(lower=0).where(eligible)


# ============================================================
# 11. RECONSTRUCT PREVIOUS DS ELIGIBILITY
# ============================================================

# Reconstruct the earlier method:
# recover actual delivery where possible,
# but retain the original parsed pickup timestamp.
#
# This is a comparator, not an execution of Stage 9B.

old_pickup = shipments["Pickup_Parsed"]

old_actual = shipments["Actual_Parsed"].where(
    ~shipments["Actual_Format"].eq("Ambiguous_Slash")
).copy()

old_recovery_needed = (
    delivered
    & (
        old_actual.isna()
        | old_actual.lt(old_pickup)
    )
)

for idx in shipments.index[old_recovery_needed]:

    shipment_id = shipments.at[idx, "Shipment_ID"]

    scan_time = unique_reliable_event(
        shipment_id,
        "delivered"
    )

    if (
        pd.notna(scan_time)
        and pd.notna(old_pickup.at[idx])
        and scan_time >= old_pickup.at[idx]
        and scan_time <= CUTOFF
    ):
        old_actual.at[idx] = scan_time

old_eligible = (
    delivered
    & old_pickup.notna()
    & old_actual.notna()
    & deadline.notna()
    & old_pickup.ge(COHORT_START)
    & old_pickup.lt(COHORT_END)
    & old_actual.ge(old_pickup)
    & old_actual.le(CUTOFF)
    & deadline.ge(old_pickup)
)

old_late = old_eligible & old_actual.gt(deadline)

shipments["Previous_Eligible_Reconstructed"] = old_eligible

shipments["Previous_Late_Reconstructed"] = (
    old_late.astype("Int64").where(old_eligible)
)

newly_eligible = shipments.loc[
    eligible & ~old_eligible
].copy()

lost_eligibility = shipments.loc[
    old_eligible & ~eligible
].copy()

new_ids = set(newly_eligible["Shipment_ID"])

print("\nNEWLY ELIGIBLE SHIPMENTS")

print(
    newly_eligible[
        [
            "Shipment_ID",
            "Pickup_Corrected",
            "Actual_Corrected",
            "Deadline",
            "Late_Delivery"
        ]
    ].to_string(index=False)
)


# ============================================================
# 12. CALCULATE CORRECTED TARGET STATISTICS
# ============================================================

eligible_count = int(eligible.sum())

late_count = int(
    shipments["Late_Delivery"].eq(1).sum()
)

on_time_count = int(
    shipments["Late_Delivery"].eq(0).sum()
)

excluded_count = len(shipments) - eligible_count

late_rate = (
    late_count / eligible_count * 100
    if eligible_count else float("nan")
)

otd_rate = (
    on_time_count / eligible_count * 100
    if eligible_count else float("nan")
)

source_counts = (
    shipments.loc[eligible, "Actual_Source"]
    .value_counts()
)

summary_values = {
    "Raw_Shipments": len(shipments_raw),
    "Exact_Shipment_Duplicates": (
        len(shipments_raw) - len(shipments)
    ),
    "Unique_Shipments": len(shipments),
    "Raw_Scans": len(scans_raw),
    "Distinct_Scans": len(scans),
    "Verified_Swaps": int(
        shipments["Swap_Verified"].sum()
    ),
    "Eligible_Original_Actual": int(
        source_counts.get("Original_Actual", 0)
    ),
    "Eligible_Missing_Actual_Recovery": int(
        source_counts.get(
            "Missing_Actual_Scan_Recovery", 0
        )
    ),
    "Eligible_Verified_Swaps": int(
        source_counts.get(
            "Verified_Timestamp_Swap", 0
        )
    ),
    "Eligible_Shipments": eligible_count,
    "Excluded_Shipments": excluded_count,
    "On_Time": on_time_count,
    "Late": late_count,
    "OTD_Rate_Percent": round(otd_rate, 4),
    "Late_Rate_Percent": round(late_rate, 4),
    "Transit_Eligible": int(transit_eligible.sum()),
    "Mean_Transit_Hours": round(
        shipments["Transit_Hours"].mean(), 4
    ),
    "Observation_Cutoff": str(CUTOFF),
    "Deadline_Hour": DEADLINE_HOUR,
    "Status": "Provisional_Pending_DA_Reconciliation"
}

target_summary = pd.DataFrame(
    summary_values.items(),
    columns=["Metric", "Value"]
)


# ============================================================
# 13. COMPARE WITH PREVIOUS AND TEAM RESULTS
# ============================================================

comparison = pd.DataFrame([
    {
        "Metric": "Eligible_Shipments",
        "Previous_DS_Reported": 8641,
        "Previous_Method_Reconstructed": int(
            old_eligible.sum()
        ),
        "Corrected_Python_Result": eligible_count,
        "Team_Expected": 8646
    },
    {
        "Metric": "Excluded_Shipments",
        "Previous_DS_Reported": 363,
        "Previous_Method_Reconstructed": (
            len(shipments) - int(old_eligible.sum())
        ),
        "Corrected_Python_Result": excluded_count,
        "Team_Expected": 358
    },
    {
        "Metric": "On_Time",
        "Previous_DS_Reported": 7097,
        "Previous_Method_Reconstructed": int(
            (old_eligible & ~old_late).sum()
        ),
        "Corrected_Python_Result": on_time_count,
        "Team_Expected": 7097
    },
    {
        "Metric": "Late",
        "Previous_DS_Reported": 1544,
        "Previous_Method_Reconstructed": int(
            old_late.sum()
        ),
        "Corrected_Python_Result": late_count,
        "Team_Expected": 1549
    }
])

comparison["Matches_Team_Expected"] = (
    comparison["Corrected_Python_Result"]
    == comparison["Team_Expected"]
)

comparison["Previous_Method_Matches_Reported"] = (
    comparison["Previous_DS_Reported"]
    == comparison["Previous_Method_Reconstructed"]
)


# ============================================================
# 14. RECORD UNRESOLVED TIMESTAMP EXCEPTIONS
# ============================================================

scan_exceptions = scans.loc[
    scans["Reliable_Event_Time"].isna(),
    [
        "Shipment_ID",
        "Event_ID",
        "Event_Type",
        "Event_DateTime",
        "Event_Format"
    ]
].copy()

scan_exceptions["Source_Dataset"] = "Scan_Events"

shipment_exceptions = shipments.loc[
    shipments["Pickup_Corrected"].isna()
    | (
        delivered
        & (
            shipments["Actual_Corrected"].isna()
            | shipments["Actual_Corrected"].lt(
                shipments["Pickup_Corrected"]
            )
            | shipments["Deadline"].isna()
            | shipments["Deadline"].lt(
                shipments["Pickup_Corrected"]
            )
        )
    ),
    [
        "Shipment_ID",
        "Pickup_DateTime",
        "Delivery_DateTime",
        "Promised_Delivery_Date",
        "Pickup_Resolution",
        "Actual_Source"
    ]
].copy()

shipment_exceptions["Source_Dataset"] = "Shipments"

unresolved = pd.concat(
    [scan_exceptions, shipment_exceptions],
    ignore_index=True
)


# ============================================================
# 15. VALIDATE EXPECTED RECONCILIATION
# ============================================================

assert eligible_count == on_time_count + late_count

assert (
    eligible_count + excluded_count
    == len(shipments)
)

assert source_counts.sum() == eligible_count

assert shipments.loc[
    ~eligible, "Late_Delivery"
].isna().all()

assert shipments.loc[
    eligible, "Shipment_ID"
].is_unique

checks = {
    "Unique_Shipments_9004": len(shipments) == 9004,
    "Distinct_Scans_52950": len(scans) == 52950,
    "Verified_Swaps_12": (
        int(shipments["Swap_Verified"].sum()) == 12
    ),
    "Missing_Actual_Recoveries_60": (
        int(recovery_audit["Recovery_Verified"].sum()) == 60
    ),
    "Ambiguous_Pickups_8": (
        int(ambiguous_pickups.sum()) == 8
    ),
    "Day_First_Corroborated_Pickups_8": (
        pickup_audit["Resolution"]
        .eq("Day_First_Corroborated")
        .sum() == 8
    ),
    "Equal_Day_Month_Scans_8": (
        scans["Event_Format"]
        .eq("Equal_Day_Month")
        .sum() == 8
    ),
    "Ambiguous_Scans_56": (
        scans["Event_Format"]
        .eq("Ambiguous_Slash")
        .sum() == 56
    ),
    "Eligible_8646": eligible_count == 8646,
    "On_Time_7097": on_time_count == 7097,
    "Late_1549": late_count == 1549,
    "Original_Actual_8574": (
        source_counts.get("Original_Actual", 0) == 8574
    ),
    "Eligible_Missing_Recovery_60": (
        source_counts.get(
            "Missing_Actual_Scan_Recovery", 0
        ) == 60
    ),
    "Eligible_Verified_Swaps_12": (
        source_counts.get(
            "Verified_Timestamp_Swap", 0
        ) == 12
    ),
    "Previous_Method_Reproduced": (
        comparison[
            "Previous_Method_Matches_Reported"
        ].all()
    ),
    "Five_Expected_Shipment_IDs": (
        new_ids == EXPECTED_NEW_IDS
    ),
    "All_New_Shipments_Late": (
        len(newly_eligible) == 5
        and newly_eligible["Late_Delivery"].eq(1).all()
    ),
    "No_Previous_Eligible_Shipments_Lost": (
        lost_eligibility.empty
    ),
    "No_Previous_Eligible_Labels_Changed": (
        shipments.loc[
            old_eligible & eligible,
            "Late_Delivery"
        ].eq(
            shipments.loc[
                old_eligible & eligible,
                "Previous_Late_Reconstructed"
            ]
        ).all()
    ),
    "Raw_Files_Unchanged": all(
        file_hash(path) == original_hash
        for path, original_hash in source_hashes.items()
    )
}

validation = pd.DataFrame(
    [
        {
            "Validation_Check": name,
            "Result": "PASS" if passed else "REVIEW"
        }
        for name, passed in checks.items()
    ]
)


# ============================================================
# 16. EXPORT REPORTS
# ============================================================

audit_columns = [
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

outputs = {
    "timestamp_swap_audit.csv": swap_audit,
    "ambiguous_pickup_audit.csv": pickup_audit,
    "missing_actual_recovery_audit.csv": recovery_audit,
    "timestamp_reconciliation_summary.csv": format_summary,
    "prediction_target_comparison.csv": comparison,
    "newly_eligible_shipments.csv": (
        newly_eligible[audit_columns]
    ),
    "corrected_prediction_target_summary.csv": target_summary,
    "unresolved_timestamp_exceptions.csv": unresolved,
    "timestamp_reconciliation_checks.csv": validation,
    "corrected_historical_labels.csv": shipments.loc[
        eligible, audit_columns
    ]
}

for filename, dataframe in outputs.items():

    destination = REPORTS / filename

    dataframe.to_csv(
        destination,
        index=False
    )

    print(f"Saved: {filename} ({len(dataframe)} rows)")


# ============================================================
# 17. FINAL RESULTS
# ============================================================

print("\nCORRECTED PREDICTION TARGET")
print("-" * 70)
print(target_summary.to_string(index=False))

print("\nPREVIOUS VERSUS CORRECTED RESULTS")
print("-" * 70)
print(comparison.to_string(index=False))

print("\nVALIDATION CHECKS")
print("-" * 70)
print(validation.to_string(index=False))

failed_checks = validation.loc[
    validation["Result"].eq("REVIEW")
]

print("\nFINAL STATUS")
print("-" * 70)
print(f"Checks passed: {len(validation) - len(failed_checks)}")
print(f"Checks requiring review: {len(failed_checks)}")
print("Original source records modified: No")
print("Model trained: No")
print("Formal dataset approval: Pending")

if failed_checks.empty:

    print("\nSTAGE 9D: EXPECTED RECONCILIATION REPRODUCED")

else:

    print("\nSTAGE 9D: INVESTIGATION REQUIRES REVIEW")
    print("Do not treat the output as a validated dataset.")

print("=" * 70)
