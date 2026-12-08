
# ==================================================
# PROJECT: Dime Logistics - Group 5
# STAGE: Missing Value Investigation
# ==================================================

import pandas as pd
from pathlib import Path

# 1. Define project paths
PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DATA = PROJECT_ROOT / "data" / "raw"
REPORTS = PROJECT_ROOT / "reports"

REPORTS.mkdir(parents=True, exist_ok=True)

# 2. Load relevant datasets
scan_events = pd.read_csv(RAW_DATA / "Scan_Events.csv")
delay_log = pd.read_csv(RAW_DATA / "Delay_Log.csv")
shipments = pd.read_csv(RAW_DATA / "Shipments.csv")
hub_master = pd.read_csv(RAW_DATA / "Hub_Master.csv")

# 3. Inspect actual column names
print("\nSCAN EVENTS COLUMNS")
print(scan_events.columns.tolist())

print("\nSHIPMENTS COLUMNS")
print(shipments.columns.tolist())

print("\nDELAY LOG COLUMNS")
print(delay_log.columns.tolist())

# 4. Investigate missing Hub_ID
print("\nMISSING HUB IDENTIFIERS")
print("=" * 60)

missing_hubs = scan_events[
    scan_events["Hub_ID"].isna()
]

print("Total missing Hub_ID:", len(missing_hubs))

# Identify categorical columns for investigation
for column in scan_events.columns:
    if 1 < scan_events[column].nunique() <= 20:
        print(f"\nMissing Hub_ID by {column}:")
        print(missing_hubs[column].value_counts(dropna=False))

# 5. Investigate missing delivery dates
print("\nMISSING DELIVERY DATETIME")
print("=" * 60)

missing_delivery = shipments[
    shipments["Delivery_DateTime"].isna()
]

print("Total missing delivery dates:", len(missing_delivery))

# Identify possible shipment status columns
for column in shipments.columns:
    if "status" in column.lower():
        print(f"\nMissing delivery dates by {column}:")
        print(missing_delivery[column].value_counts(dropna=False))

# 6. Investigate missing customer identifiers
print("\nMISSING CUSTOMER IDENTIFIERS")
print("=" * 60)

missing_customers = shipments[
    shipments["Customer_ID"].isna()
]

print("Total missing Customer_ID:", len(missing_customers))

# 7. Investigate missing driver identifiers
print("\nMISSING DRIVER IDENTIFIERS")
print("=" * 60)

missing_drivers = shipments[
    shipments["Driver_ID"].isna()
]

print("Total missing Driver_ID:", len(missing_drivers))

# 8. Investigate missing delay reasons
print("\nMISSING DELAY REASONS")
print("=" * 60)

missing_reasons = delay_log[
    delay_log["Delay_Reason"].isna()
]

print("Total missing Delay_Reason:", len(missing_reasons))

# 9. Preliminary hub relationship validation
print("\nHUB IDENTIFIER VALIDATION")
print("=" * 60)

valid_hubs = set(hub_master["Hub_ID"].dropna())

scan_hubs = set(scan_events["Hub_ID"].dropna())

unmatched_hubs = scan_hubs - valid_hubs

print("Distinct master hub IDs:", len(valid_hubs))
print("Distinct scan hub IDs:", len(scan_hubs))
print("Unmatched distinct hub IDs:", len(unmatched_hubs))

unmatched_records = scan_events[
    scan_events["Hub_ID"].notna()
    & ~scan_events["Hub_ID"].isin(valid_hubs)
]

print("Records with unmatched Hub_ID:", len(unmatched_records))

# 10. Save investigation summary
summary = pd.DataFrame([
    {
        "Dataset": "Scan_Events",
        "Column": "Hub_ID",
        "Missing_Values": len(missing_hubs)
    },
    {
        "Dataset": "Delay_Log",
        "Column": "Delay_Reason",
        "Missing_Values": len(missing_reasons)
    },
    {
        "Dataset": "Shipments",
        "Column": "Delivery_DateTime",
        "Missing_Values": len(missing_delivery)
    },
    {
        "Dataset": "Shipments",
        "Column": "Customer_ID",
        "Missing_Values": len(missing_customers)
    },
    {
        "Dataset": "Shipments",
        "Column": "Driver_ID",
        "Missing_Values": len(missing_drivers)
    }
])

summary["Decision"] = "Pending investigation"

summary.to_csv(
    REPORTS / "missing_value_investigation.csv",
    index=False
)

print("\nMissing value investigation completed.")
print("Investigation summary saved successfully.")
