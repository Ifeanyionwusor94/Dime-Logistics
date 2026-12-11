# Dime-Logistics

# Dime Logistics — Intercity Transit Project

## 1. Project Overview

The Dime Logistics Intercity Transit Project is a
collaborative Group 5 project involving Data Science,
Data Analytics, Business Analysis and Project Management.

This repository focuses on data profiling, data quality
assessment, data cleaning, validation and preparation
of logistics datasets for downstream analysis.

## 2. Project Objectives

The objectives of this workstream are to:

- Assess the structure and quality of logistics datasets.
- Identify missing values and duplicate records.
- Investigate inconsistent identifiers.
- Evaluate candidate primary and composite keys.
- Validate relationships between datasets.
- Standardise data formats and data types.
- Investigate anomalies and potential outliers.
- Develop a reproducible data-cleaning pipeline.
- Prepare reliable datasets for downstream analytics
  and potential machine learning applications.

## 3. Author and Role

- Author: Ifeanyi Onwusor
- Role: Data Scientist
- Team: Group 5
- Organisation: Dime Logistics
- Project: Intercity Transit Project

## 4. Dataset Description

The project contains 11 source files, comprising
10 CSV datasets and one Excel data dictionary.

| File | Description |
|---|---|
| Carrier_Master.csv | Carrier reference data |
| Customer_Master.csv | Customer reference data |
| Delay_Log.csv | Shipment delay records |
| Driver_Master.csv | Driver reference data |
| Hub_Master.csv | Logistics hub reference data |
| Hub_Staffing_Weekly.csv | Weekly hub staffing data |
| Lane_Master.csv | Transportation lane reference data |
| Scan_Events.csv | Shipment scanning events |
| Shipments.csv | Shipment records |
| Weather_Daily.csv | Daily weather records |
| Dime_Data_Dictionary.xlsx | Dataset definitions and metadata |

Dataset descriptions are preliminary and subject to
verification against the official data dictionary.

## 5. Technology Stack

- Python
- Pandas
- NumPy
- Matplotlib
- Seaborn
- OpenPyXL
- Visual Studio Code
- Windows PowerShell
- Git
- GitHub
- Python Virtual Environment

## 6. Repository Structure

```text
Dime-Logistics/
│
├── data/
│   ├── raw/
│   ├── cleaned/
│   └── processed/
│
├── documentation/
├── notebooks/
├── reports/
├── scripts/
│   ├── 01_data_profiling.py
│   ├── 02_data_quality_assessment.py
│   ├── 03_missing_value_investigation.py
│   ├── 04_hub_identifier_investigation.py
│   ├── 05_duplicate_record_investigation.py
│   └── 06_primary_key_investigation.py
│
├── tests/
├── .gitignore
├── requirements.txt
└── README.md
```

The structure includes local working directories
that are intentionally excluded from GitHub.

## 7. Environment Setup

### Clone the repository

```powershell
git clone https://github.com/Ifeanyionwusor94/Dime-Logistics.git
cd Dime-Logistics
```

### Switch to the development branch

```powershell
git switch data-cleaning
```

### Create a virtual environment

```powershell
python -m venv .venv
```

### Activate the virtual environment

```powershell
.\.venv\Scripts\Activate.ps1
```

### Install project dependencies

```powershell
python -m pip install -r requirements.txt
```

### Prepare the local directories

```powershell
New-Item -ItemType Directory -Force -Path data/raw,data/cleaned,data/processed,reports,documentation,notebooks,tests
```

Obtain the source datasets through the authorised
project data-sharing channel and place them in
the data/raw directory.

## 8. Data-Cleaning Methodology

The data preparation workflow follows a structured
and reproducible approach:

1. Data acquisition
2. Data understanding
3. Initial data profiling
4. Data quality assessment
5. Missing value investigation
6. Identifier consistency investigation
7. Duplicate record investigation
8. Primary and composite key validation
9. Data type standardisation
10. Outlier investigation
11. Business rule validation
12. Foreign key validation
13. Data cleaning and transformation
14. Post-cleaning quality assessment
15. Data integration and preparation
16. Documentation and handover

## 9. Script Execution

Run the following commands from the project root
directory in the VS Code PowerShell terminal.

### Data profiling

```powershell
python scripts/01_data_profiling.py
```

### Data quality assessment

```powershell
python scripts/02_data_quality_assessment.py
```

### Missing value investigation

```powershell
python scripts/03_missing_value_investigation.py
```

### Hub identifier investigation

```powershell
python scripts/04_hub_identifier_investigation.py
```

### Duplicate record investigation

```powershell
python scripts/05_duplicate_record_investigation.py
```

### Primary key investigation

```powershell
python scripts/06_primary_key_investigation.py
```

## 10. Data Quality Assessment

The initial investigation evaluates:

- Dataset dimensions
- Column data types
- Missing values
- Exact duplicate records
- Identifier formatting inconsistencies
- Candidate primary key uniqueness
- Potential referential integrity issues

Detailed investigation results are maintained
in local reports and may be shared through
authorised project channels.

## 11. Generated Reports

The following reports have been generated locally:

- data_inventory.csv
- column_quality_report.csv
- missing_values_report.csv
- missing_value_investigation.csv
- hub_identifier_investigation.csv
- duplicate_records_report.csv
- primary_key_investigation.csv

## 12. Project Progress

- [x] Development environment setup
- [x] GitHub repository configuration
- [x] Dataset acquisition
- [x] Initial data profiling
- [x] Data quality assessment
- [x] Missing value investigation
- [x] Hub identifier investigation
- [x] Duplicate record investigation
- [x] Primary key investigation script
- [ ] Primary key results interpretation
- [ ] Composite key validation
- [ ] Data type standardisation
- [ ] Outlier investigation
- [ ] Business rule validation
- [ ] Foreign key validation
- [ ] Data cleaning and transformation
- [ ] Post-cleaning quality assessment
- [ ] Data integration
- [ ] Final documentation and handover

## 13. Version Control Strategy

The repository uses a branch-based Git workflow.

- main: Stable project branch.
- data-cleaning: Active development branch for
  data quality investigation and preparation.

Changes are reviewed, tested and committed
incrementally before being considered for
integration into the main branch.

## 14. Data Confidentiality

Raw datasets, cleaned datasets, processed datasets,
generated reports, virtual environments and sensitive
configuration files are excluded from version control
through the .gitignore configuration.

Source data must not be publicly distributed without
appropriate authorisation.

Original datasets are preserved in their raw form.
Cleaning transformations will be applied to separate
working copies.

## 15. Limitations and Pending Decisions

- Formal primary and composite key definitions
  require validation.
- Missing value treatment requires business context.
- Duplicate removal rules require confirmation.
- Identifier correction rules require validation.
- Project-specific acceptance criteria require
  confirmation from relevant stakeholders.
- Proposed cleaning decisions must not be treated
  as approved business rules.

## 16. Project Status

Current phase: Data Quality Investigation

The project is under active development.
Data quality issues are being investigated before
permanent cleaning transformations are applied.

## 17. Acknowledgements

Dime Logistics Group 5 project team:

- Data Science
- Data Analytics
- Business Analysis
- Project Management


## 7. Composite Key Investigation

### Objective

To investigate candidate primary and composite keys,
assess their completeness and uniqueness, and establish
suitable identifiers for downstream data integration.

### Script

`scripts/07_composite_key_investigation.py`

### Methodology

- Evaluate individual and composite candidate keys.
- Identify missing key values.
- Identify duplicate key combinations.
- Calculate key uniqueness percentages.
- Compare raw records with records after excluding
  exact duplicates in memory.
- Independently verify Shipment_ID and Event_ID.

### Key Findings

| Dataset | Proposed Primary Key | Unique Keys | Uniqueness |
|---|---|---:|---:|
| Shipments | Shipment_ID | 9004 | 100% |
| Scan_Events | Event_ID | 52950 | 100% |
| Delay_Log | Delay_ID | 1257 | 100% |

The Shipments and Scan_Events results apply after
excluding exact duplicates in memory.

Shipment_ID and Load_Batch_ID form a technically unique
composite key. However, Shipment_ID alone is sufficient
for uniqueness in the investigated dataset.

Composite keys containing Hub_ID or Delay_Reason
were incomplete because of missing values.

Independent verification confirmed 9004 distinct
Shipment_ID values, correcting the earlier reported
figure of 900 for the current dataset.

### Generated Report

`reports/composite_key_investigation.csv`

### Status

Preliminary technical investigation completed.

Candidate keys remain subject to business validation
and formal approval.

No original dataset records have been modified.

### Next Stage

Foreign key validation and referential integrity assessment.



## 8. Foreign Key Validation and Referential Integrity

### Objective

Assess relationships between operational datasets and master
datasets to identify missing foreign keys, unmatched identifiers,
duplicate reference keys and potential join integrity issues.

### Investigation Script

`scripts/08_foreign_key_validation.py`

### Generated Reports

- `reports/foreign_key_validation.csv`
- `reports/foreign_key_unmatched_identifiers.csv`

### Investigation Findings

A total of 13 candidate foreign key relationships were investigated.

| Relationship | Missing Keys | Unmatched Rows |
|---|---:|---:|
| Shipments to Customer_Master | 40 | 0 |
| Shipments to Driver_Master | 35 | 0 |
| Scan_Events to Hub_Master | 17,808 | 337 |

The remaining 10 relationships had no missing or unmatched
foreign keys reported.

### Customer Master Investigation

- Original records: 912
- Exact duplicate records: 3
- Additional duplicate Customer_ID occurrences: 9
- Customer segment conflicts resolved through simulated normalisation: 9
- Simulated cleaned records: 900
- Remaining duplicate Customer_IDs: 0
- Lost Customer_IDs: 0

The conflicting customer segment values were attributable
to inconsistent capitalisation.

A simulated left join between Shipments and the standardised
Customer_Master produced 9,004 shipment records without
generating additional rows.

### Hub Identifier Investigation

- Original scan records: 53,130
- Missing Hub_ID values: 17,808
- Unmatched non-null Hub_ID values before normalisation: 337
- Unmatched non-null Hub_ID values after normalisation: 0
- Additional rows generated during simulated join: 0

All missing Hub_ID values occurred within the following
event categories:

| Event Type | Missing Hub IDs |
|---|---:|
| Picked Up | 9,036 |
| Delivered | 8,680 |
| Returned to Sender | 92 |
| Total | 17,808 |

These missing values are potentially structurally applicable
to non-hub events and require business confirmation before
being classified as not applicable.

### Missing Shipment Identifier Investigation

After excluding exact duplicate shipment records in memory:

| Metric | Records |
|---|---:|
| Total shipments | 9,004 |
| Missing Customer_ID only | 40 |
| Missing Driver_ID only | 35 |
| Both identifiers missing | 0 |
| At least one identifier missing | 75 |
| Both identifiers populated | 8,929 |

Approximately 0.83% of shipment records have either
Customer_ID or Driver_ID missing.

### Proposed Cleaning Rules

- Standardise Customer_Segment capitalisation.
- Remove confirmed duplicate customer records.
- Standardise Hub_ID values using whitespace removal
  and consistent capitalisation.
- Preserve potentially legitimate missing Hub_ID values
  pending business confirmation.
- Retain and flag missing Customer_ID values.
- Retain and flag missing Driver_ID values.
- Avoid assigning fabricated identifiers.
- Validate join cardinality before dataset integration.

### Status

Preliminary foreign key investigation completed.

Proposed cleaning rules and dataset relationships remain
subject to business validation and formal approval.

Supplementary investigation commands require incorporation
into a reproducible script before final handover.

No original dataset records have been modified.

### Next Stage

Data type validation and format consistency assessment.



## 9. Prediction Target and Scoring Point Investigation

### Objective

Define and validate a binary classification target for
predicting late shipment deliveries before the delivery
outcome is known.

### Investigation Script

`scripts/09_prediction_target_investigation.py`

### Proposed Prediction Target

Target variable: `Late_Delivery`

- 0 = Delivered on or before the promised delivery date.
- 1 = Delivered after the promised delivery date.

The comparison uses calendar dates rather than exact
delivery times because the promised delivery field
contains a date without a specified time.

### Proposed Scoring Point

The model will provisionally generate a late delivery
risk prediction at shipment pickup.

Only information available at or before pickup should
be used as predictive features.

### Shipment Identifier Validation

| Metric | Result |
|---|---:|
| Original records | 9029 |
| Exact duplicate records | 25 |
| Records after duplicate exclusion | 9004 |
| Unique Shipment IDs | 9004 |
| Remaining duplicate Shipment IDs | 0 |
| Missing Shipment IDs | 0 |

Shipment_ID is technically suitable as a candidate
primary key after exact duplicate exclusion.

### Prediction Target Distribution

| Metric | Result |
|---|---:|
| Deduplicated records | 9004 |
| Eligible modelling records | 8467 |
| Excluded records | 537 |
| On-time records | 7696 |
| Late records | 771 |
| On-time percentage | 90.89% |
| Late delivery percentage | 9.11% |

### Exclusion Reasons

| Reason | Records |
|---|---:|
| Not delivered | 358 |
| Missing or invalid pickup only | 107 |
| Missing or invalid actual delivery only | 59 |
| Delivery before pickup only | 9 |
| Delivery and promised dates before pickup | 3 |
| Missing or invalid pickup and actual delivery | 1 |
| Total | 537 |

### Class Imbalance

The target distribution indicates class imbalance,
with late deliveries representing approximately 9.11%
of eligible records.

Model evaluation should include precision, recall,
F1-score, ROC-AUC and PR-AUC.

### Data Leakage Prevention

The following outcome-related variables must not be
used as direct predictive features at pickup:

- Delivery_DateTime
- Final Delivery_Status
- Delay_Reason recorded after pickup
- Hours_Late_Recorded
- Scan events occurring after pickup
- Actual transit duration

### Generated Reports

- reports/prediction_target_summary.csv
- reports/prediction_target_exceptions.csv

### Outstanding Approvals and Limitations

- Business approval of the prediction target.
- Business approval of the pickup scoring point.
- Confirmation of exact duplicate removal rules.
- Confirmation of the promised delivery deadline.
- Review of excluded and unresolved shipment records.
- Confirmation of feature availability at pickup.
- Revalidation against the approved cleaned dataset.

The current modelling population excludes non-delivered
shipments and therefore does not represent every
possible shipment outcome.

No original records have been modified.
No predictive model has been trained.



## 10. Feature Selection and Feature Register

### Objective

Identify, classify and document potential predictive features
for the delivery delay prediction model while minimising
data leakage and maintaining operational relevance.

### Investigation Script

`scripts/10_feature_selection_investigation.py`

### Methodology

- Review source variables across the available datasets.
- Assess potential predictive relevance.
- Investigate availability at the proposed pickup scoring point.
- Identify potential data leakage risks.
- Separate predictive variables from identifiers and joining keys.
- Identify variables requiring transformation.
- Propose additional engineered features.

### Feature Classification Results

| Classification | Variable Count |
|---|---:|
| Candidate | 17 |
| Conditional candidate | 8 |
| Exclude | 5 |
| Exclude current period | 2 |
| Identifier only | 1 |
| Join only | 15 |
| Review | 9 |
| Target only | 2 |
| Transform | 4 |
| Total | 63 |

### Key Findings

- 63 source variables were assessed and classified.
- 17 variables were identified as preliminary candidates.
- 8 variables were classified as conditional candidates.
- 15 variables were designated for dataset joining only.
- 9 variables require further investigation.
- 4 variables require transformation.
- 8 additional engineered features were proposed.

### Generated Reports

- `reports/feature_register.csv`
- `reports/feature_selection_summary.csv`
- `reports/engineered_feature_register.csv`

### Data Leakage Prevention

Variables containing information generated after the proposed
scoring point must not be used as predictive inputs.

Actual delivery outcomes and target-related information must
be separated from model predictors.

Current-period operational summaries must be excluded unless
their availability at the scoring point can be demonstrated.

### Outstanding Dependencies

- Business approval of the prediction target and scoring point.
- Confirmation of feature availability at pickup.
- Validation of dataset relationships and joining rules.
- Confirmation of data cleaning and transformation rules.
- Statistical feature selection and predictive relevance testing.
- Fairness and model stability assessment.

### Current Status

Preliminary feature selection and feature register investigation
completed.

All three generated reports have been verified for record counts.

Feature classifications remain provisional.

No original records have been modified.
No datasets have been joined.
No statistical feature selection has been performed.
No predictive model has been trained.

### Next Stage

Stage 11: Provisional Modelling Dataset Preparation.
