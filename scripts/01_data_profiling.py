
# ==================================================
# PROJECT: Dime Logistics - Group 5
# ROLE: Data Scientist
# STAGE: Data Inventory and Profiling
# ==================================================

# 1. Import libraries
import pandas as pd
from pathlib import Path

import utils.transport
import utils.session
# 2. Define project paths
PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DATA = PROJECT_ROOT / "data" / "raw"
REPORTS = PROJECT_ROOT / "reports"

print("Raw data location:", RAW_DATA)

# 3. Identify all CSV datasets
csv_files = sorted(RAW_DATA.glob("*.csv"))

if len(csv_files) != 10:
    raise ValueError(
        f"Expected 10 CSV datasets, found {len(csv_files)}"
    )

# 4. Load all CSV datasets
datasets = {}

for file in csv_files:
    datasets[file.stem] = pd.read_csv(file)
    print(f"Successfully loaded: {file.name}")

print("\nTotal CSV datasets loaded:", len(datasets))

# 5. Load the Excel data dictionary
data_dictionary = pd.read_excel(
    RAW_DATA / "Dime_Data_Dictionary.xlsx",
    sheet_name=None
)

print("\nData dictionary loaded successfully.")
print("Dictionary sheets:", list(data_dictionary.keys()))

# 6. Generate data inventory
inventory = []

for name, df in datasets.items():

    inventory.append({
        "Dataset": name,
        "Rows": df.shape[0],
        "Columns": df.shape[1],
        "Missing_Values": df.isna().sum().sum(),
        "Duplicate_Rows": df.duplicated().sum()
    })

# 7. Convert inventory into a DataFrame
inventory_df = pd.DataFrame(inventory)

# 8. Display the results
print("\nDIME LOGISTICS DATA INVENTORY")
print("=" * 75)
print(inventory_df.to_string(index=False))


# 9. Save the data inventory report
REPORTS.mkdir(parents=True, exist_ok=True)

output_file = REPORTS / "data_inventory.csv"

inventory_df.to_csv(output_file, index=False)

print("\nData inventory saved successfully.")
print("Report location:", output_file)
