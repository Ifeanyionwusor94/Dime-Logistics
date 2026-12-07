
# ==================================================
# PROJECT: Dime Logistics - Group 5
# STAGE: Hub Identifier Investigation
# ==================================================

import pandas as pd
from pathlib import Path

# 1. Define project paths
PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DATA = PROJECT_ROOT / "data" / "raw"
REPORTS = PROJECT_ROOT / "reports"

REPORTS.mkdir(parents=True, exist_ok=True)

# 2. Load relevant datasets
scan_events = pd.read_csv(
    RAW_DATA / "Scan_Events.csv",
    dtype={"Hub_ID": "string"}
)

hub_master = pd.read_csv(
    RAW_DATA / "Hub_Master.csv",
    dtype={"Hub_ID": "string"}
)

# 3. Display valid master hub identifiers
valid_hubs = set(hub_master["Hub_ID"].dropna())

print("\nVALID MASTER HUB IDENTIFIERS")
print("=" * 60)

for hub in sorted(valid_hubs):
    print(repr(hub))

# 4. Identify unmatched hub records
unmatched = scan_events[
    scan_events["Hub_ID"].notna()
    & ~scan_events["Hub_ID"].isin(valid_hubs)
].copy()

# 5. Count occurrences of unmatched identifiers
hub_frequency = (
    unmatched["Hub_ID"]
    .value_counts()
    .rename_axis("Original_Hub_ID")
    .reset_index(name="Frequency")
)

print("\nUNMATCHED HUB IDENTIFIERS")
print("=" * 60)
print(hub_frequency.to_string(index=False))

# 6. Test formatting standardisation
normalised_master = (
    hub_master["Hub_ID"]
    .str.strip()
    .str.upper()
)

normalised_valid_hubs = set(
    normalised_master.dropna()
)

hub_frequency["Normalised_Hub_ID"] = (
    hub_frequency["Original_Hub_ID"]
    .str.strip()
    .str.upper()
)

# 7. Check whether formatting resolves the issue
hub_frequency["Matches_After_Normalisation"] = (
    hub_frequency["Normalised_Hub_ID"]
    .isin(normalised_valid_hubs)
)

# 8. Calculate potentially recoverable records
recoverable = hub_frequency.loc[
    hub_frequency["Matches_After_Normalisation"],
    "Frequency"
].sum()

unresolved = len(unmatched) - recoverable

print("\nFORMATTING INVESTIGATION")
print("=" * 60)
print("Original unmatched records:", len(unmatched))
print("Potentially recoverable records:", recoverable)
print("Remaining unresolved records:", unresolved)

# 9. Check for master ID collisions
master_collisions = (
    normalised_master.dropna().duplicated().sum()
)

print("Normalised master duplicate IDs:",
      master_collisions)

# 10. Assign proposed investigation decisions
hub_frequency["Proposed_Decision"] = (
    hub_frequency["Matches_After_Normalisation"]
    .map({
        True: "Review formatting correction",
        False: "Requires source clarification"
    })
)

# 11. Save investigation report
hub_frequency.to_csv(
    REPORTS / "hub_identifier_investigation.csv",
    index=False
)

print("\nHUB IDENTIFIER INVESTIGATION REPORT")
print("=" * 60)
print(hub_frequency.to_string(index=False))

print("\nInvestigation completed successfully.")
print("Report saved in reports folder.")

