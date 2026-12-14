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


## 11. Revised Prediction Target and Timestamp Validation

### 11.1 Purpose

The revised prediction target investigation improves shipment
eligibility assessment, delivery deadline classification,
timestamp standardisation and delivery scan reconciliation.

### 11.2 Python Scripts

- scripts/09b_revised_prediction_target_investigation.py
- scripts/09c_timestamp_format_validation.py

### 11.3 Timestamp Quality Investigation

The original timestamp parsing method produced 108 pickup
timestamp parsing failures despite having no missing source
pickup values.

A comparison between default and day-first mixed-format
parsing produced 3,254 different interpretations.

Further format-specific investigation identified:

- 8 ambiguous slash-separated pickup timestamps.
- 56 ambiguous slash-separated scan timestamps.
- 115 records supporting the day-first convention.
- Zero month-first-only records.

An explicit timestamp parser was implemented to support:

- ISO year-first timestamps.
- ISO timestamps containing the T separator.
- Dotted year-first timestamps.
- Day-first slash-separated timestamps.
- Named-month timestamps with AM/PM notation.

### 11.4 Final Timestamp Parsing Results

| Timestamp | Unparsed records |
|---|---:|
| Pickup_DateTime | 0 |
| Promised_Delivery_Date | 0 |
| Delivery_DateTime | 60 |
| Event_DateTime | 0 |

The 60 unparsed actual delivery timestamps are consistent
with the previously identified missing source values.

### 11.5 Revised Prediction Target Results

| Metric | Result |
|---|---:|
| Original shipment records | 9,029 |
| Exact duplicates excluded | 25 |
| Deduplicated shipment records | 9,004 |
| Eligible shipments | 8,641 |
| Excluded shipments | 363 |
| On-time deliveries | 7,097 |
| Late deliveries | 1,544 |
| Late delivery percentage | 17.87% |
| Eligible original delivery timestamps | 8,574 |
| Eligible scan fallback shipments | 67 |
| Unique eligible shipment IDs | 8,641 |

### 11.6 Provisional Business Rules

- Delivery deadline: 18:00 on the promised delivery date.
- Observation cutoff: 30 September 2026, 23:59:59.
- Slash-separated dates are provisionally interpreted
  using DD/MM/YYYY.
- Validated delivery scan timestamps may provide a
  fallback for unresolved actual delivery timestamps,
  subject to Data Analyst approval.

### 11.7 Generated Reports

- reports/revised_prediction_target_summary.csv
- reports/delivery_scan_reconciliation.csv
- reports/prospective_scoring_summary.csv
- reports/revised_exclusion_summary.csv
- reports/timestamp_format_validation.csv

### 11.8 Outstanding Dependencies and Limitations

- Data Analyst confirmation of the day-first convention.
- Validation of delivery scan fallback reliability.
- Business confirmation of the delivery deadline.
- Confirmation of the common reporting clock.
- Confirmation of original promised delivery semantics.
- Historical as-of open shipment status remains unverified.
- Prediction target and scoring point remain provisional.
- Feature availability must be reviewed against the
  revised scoring point.

No original source records have been modified.

No predictive model has been trained.

### 11.9 Next Stage

Prepare the provisional modelling dataset, validate
feature availability, prevent data leakage and establish
a chronological model evaluation strategy.



## 12. Stage 9D - Timestamp Reconciliation

### Date
13 December 2026

### Objective
Reproduce the revised historical prediction target
following the BA-DA-DS Technical Handoff v0.3,
KPI Definitions v0.13 and Business Rules v0.14.

### Python Implementation

Script:
`scripts/09d_timestamp_reconciliation.py`

The investigation includes:

- Exact duplicate removal.
- Explicit timestamp format validation.
- Scan-corroborated pickup and delivery corrections.
- Recovery of missing actual delivery timestamps.
- Historical prediction target reconstruction.
- Comparison with previous Stage 9B results.
- Preservation of original records and correction lineage.

### Reconciliation Results

| Metric | Previous Stage 9B | Corrected Stage 9D |
|---|---:|---:|
| Unique shipments | 9,004 | 9,004 |
| Eligible shipments | 8,641 | 8,646 |
| Excluded shipments | 363 | 358 |
| On-time deliveries | 7,097 | 7,097 |
| Late deliveries | 1,544 | 1,549 |
| On-time delivery rate | 82.13% | 82.08% |
| Late-delivery rate | 17.87% | 17.92% |

### Timestamp Validation Findings

- 12 scan-corroborated timestamp swaps verified.
- 60 missing actual delivery timestamps recovered.
- 8 ambiguous pickup timestamps corroborated.
- 8 equal-day/month scan timestamps classified.
- 56 ambiguous scan timestamps remain flagged.
- 5 additional eligible late shipments identified.
- Previous Stage 9B aggregate results reproduced.
- All 20 programmed reconciliation checks passed.
- Original source files remain unchanged.

### Generated Reports

- timestamp_swap_audit.csv
- ambiguous_pickup_audit.csv
- missing_actual_recovery_audit.csv
- timestamp_reconciliation_summary.csv
- prediction_target_comparison.csv
- newly_eligible_shipments.csv
- corrected_prediction_target_summary.csv
- unresolved_timestamp_exceptions.csv
- timestamp_reconciliation_checks.csv
- corrected_historical_labels.csv

Reports are retained locally and excluded from Git
to protect shipment-level information.

### Governance and Limitations

The prediction target and scoring specification
were formally approved under G5ITP-16.

Stage 9D reproduces the expected provisional
reconciliation results. Passing the programmed
checks does not constitute formal dataset approval.

Data Analyst reconciliation, scoring-time feature
availability and independent QA remain necessary.

No predictive model has been trained.
No original source records have been modified.

### Reproduction

Run from the project root:

```powershell
python scripts/09d_timestamp_reconciliation.py
```

### Jira References

- G5ITP-16: Prediction target and scoring point.
- G5ITP-31: Feature register and baseline model.

### Next Stage

Stage 10B - Revised Feature Selection and
Scoring-Time Availability Review.



## 13. Stage 10B - Revised Feature Selection and Scoring-Time Availability Review

### Date
13 December 2026

### Objective

Review the original feature register against the
approved pickup-scoring specification and corrected
Stage 9D historical prediction target.

Prevent temporal data leakage and establish a
provisional baseline feature allowlist.

### Python Implementation

Script:
`scripts/10b_scoring_time_feature_review.py`

### Reference Population

- Unique shipments: 9,004
- Eligible historical shipments: 8,646
- Excluded shipments: 358
- On-time deliveries: 7,097
- Late deliveries: 1,549
- Late-delivery rate: 17.92%

Reference: Prediction Target and Scoring Point v1.3.

### Source Feature Classification

| Decision | Feature Count |
|---|---:|
| Join only | 18 |
| Conditional candidate | 16 |
| Exclude initial baseline | 8 |
| Hold for temporal validation | 8 |
| Exclude | 4 |
| Baseline candidate | 4 |
| Transform only | 2 |
| Target or eligibility only | 2 |
| Identifier only | 1 |
| Total | 63 |

### Engineered Feature Review

- Original engineered features retained: 8
- New engineered feature introduced: 1
- Total engineered register entries: 9
- Baseline candidates: 6
- Conditional candidates: 2
- Superseded features: 1

Hours_Until_Deadline replaces Days_Until_Deadline
in the proposed initial baseline.

The original definition remains in the register
for traceability.

### Provisional Baseline Allowlist

Original features:

1. Service_Level
2. Weight_kg
3. Parcel_Count
4. Promised_Transit_Days

Engineered features:

5. Pickup_Hour
6. Pickup_DayOfWeek
7. Pickup_Month
8. Is_Weekend
9. Weight_Per_Parcel
10. Hours_Until_Deadline

Total: 10 proposed predictors.

### Leakage Prevention

- Exclude actual delivery timestamps from predictors.
- Exclude final delivery status from predictors.
- Exclude outcome-related delay information.
- Exclude scan events from the initial baseline.
- Hold observed weather pending temporal validation.
- Hold actual staffing and overtime information.
- Require historical validity for master-data joins.
- Do not use retrospective timestamp corrections
  as scoring-time information without validation.
- Retain pickup scores without dynamic rescoring.

### Generated Reports

| Report | Records |
|---|---:|
| revised_feature_register.csv | 63 |
| revised_engineered_feature_register.csv | 9 |
| scoring_time_feature_summary.csv | 12 |
| baseline_feature_allowlist.csv | 10 |

All four generated reports were reviewed.
Classification counts reconcile with the registers.

Reports remain excluded from Git.

### Governance and Limitations

This stage is a rule-based feature availability
review, not statistical feature selection.

All baseline candidates remain provisional.

Scoring-time availability, data quality, feature
redundancy and historical validity require further
validation.

No raw source records modified.
No dataset joins performed.
No engineered feature values calculated.
No predictive model trained.

Formal dataset and feature approvals remain pending.

### Reproduction

Run from the project root:

```powershell
python scripts/10b_scoring_time_feature_review.py
```

### Jira Reference

G5ITP-31 - Register scoring-time features and
build transparent baseline.

### Next Stage

Provisional Modelling Dataset Preparation.

Prepare leakage-safe feature transformations,
historical eligibility, chronological partitions
and reusable baseline pipelines.

Model fitting remains subject to required
data and feature validation.



---

## Stage 11 — Provisional Modelling Dataset Preparation

### Status

- Technical preparation: Completed
- Dataset classification: Provisional
- Formal dataset approval: Pending
- Model fitting authorization: Not granted
- Model training: Not performed
- Jira work item: G5ITP-31
- Date: 13 December 2026

### Python Script

`scripts/11_provisional_modelling_dataset.py`

### Objective

Prepare a reproducible historical modelling dataset
using the corrected Stage 9D historical labels,
Stage 10B provisional feature allowlist and approved
prototype prediction target and scoring specification.

The preparation process preserves historical records,
separates predictors from outcome-related information,
investigates temporal leakage risks and establishes
provisional chronological evaluation partitions.

### Methodology

Stage 11 consists of the following components:

1. Part A — Configuration and preparation.
2. Part B — Historical label validation.
3. Part C1 — Shipment feature integration.
4. Part C2 — Provisional feature engineering.
5. Part D1 — Feature quality investigation.
6. Part D2 — Scoring-time availability and structural
   leakage validation.
7. Part E — Predictor, target and metadata separation.
8. Part F — Chronological dataset partitioning.
9. Part G — Provisional dataset export and validation.

### Historical Modelling Population

| Metric | Result |
|---|---:|
| Unique historical shipments | 8646 |
| On-time shipments | 7097 |
| Late shipments | 1549 |
| Late delivery rate | 17.92% |
| Provisional predictors | 10 |
| Target variables | 1 |
| Final audit metadata fields | 37 |
| Records removed during Stage 11 | 0 |

### Provisional Predictor Allowlist

Direct features:

- Service_Level
- Weight_kg
- Parcel_Count
- Promised_Transit_Days

Engineered features:

- Pickup_Hour
- Pickup_DayOfWeek
- Pickup_Month
- Is_Weekend
- Weight_Per_Parcel
- Hours_Until_Deadline

All ten predictors remain subject to historical
scoring-time availability verification and approval.

Outcome-related fields, shipment identifiers,
retrospective correction indicators and audit metadata
are excluded from the predictor matrix.

### Target Variable

`Late_Delivery`

- Class 0: Delivery at or before the original
  promised delivery date at 18:00.
- Class 1: Delivery strictly after the original
  promised delivery date at 18:00.

The approved prototype uses a common-clock assumption,
with timezone and daylight-saving validation pending.

### Feature Quality Findings

- 88 service-level values provisionally standardized.
- 9 original service-level categories consolidated
  into 3 categories.
- 13 shipments contain incomplete predictors.
- 20 shipments require retrospective feature review.
- Numerical outliers retained for investigation.
- No missing values imputed.
- No numerical values capped or removed.
- No scaling or model-specific encoding performed.

### Chronological Dataset Partitioning

A provisional 70:15:15 chronological split was
constructed using corrected historical pickup
timestamps for retrospective partition planning.

| Partition | Records | On Time | Late | Late Rate |
|---|---:|---:|---:|---:|
| Training | 6052 | 5214 | 838 | 13.85% |
| Validation | 1297 | 986 | 311 | 23.98% |
| Testing | 1297 | 897 | 400 | 30.84% |
| Total | 8646 | 7097 | 1549 | 17.92% |

Temporal boundaries:

- Validation start: 2026-07-16 09:35:00
- Testing start: 2026-08-24 08:38:00
- Observation cutoff: 2026-09-30 23:59:59

The increasing late delivery rate across partitions
indicates a change in the observed target distribution.
Further investigation is required before concluding
that concept drift has occurred.

### Temporal Leakage and Governance Findings

| Metric | Records |
|---|---:|
| Training outcome boundary conflicts | 93 |
| Validation outcome boundary conflicts | 83 |
| Testing outcome boundary conflicts | 0 |
| Total outcome boundary conflicts | 176 |
| Without known outcome boundary conflicts | 8470 |
| Partition assignment reviews | 8 |
| Combined audit review required | 196 |
| Without combined audit flags | 8450 |
| Verified label availability | 0 |
| Authorized for model fitting | 0 |

All historical records have been retained for audit
and reproducibility purposes.

Outcome event timestamps do not establish when labels
became available to the historical scoring system.

The 8470 records without known outcome boundary
conflicts and the 8450 records without combined audit
flags must not be interpreted as approved modelling
populations.

Retrospective review indicators are not operational
scoring eligibility rules or model predictors.

### Validation Results

| Component | Passed | Failed |
|---|---:|---:|
| Historical label validation | 20 | 0 |
| Shipment feature integration | 14 | 0 |
| Feature engineering | 16 | 0 |
| Feature quality investigation | 13 | 0 |
| Structural leakage validation | 23 | 0 |
| Dataset separation | 27 | 0 |
| Chronological partitioning | 21 | 0 |
| Final dataset validation | 26 | 0 |
| Total | 160 | 0 |

The local pipeline reports 160 successful programmed
validation checks.

These checks support technical reproducibility and
structural integrity but do not constitute independent
raw-data verification, formal temporal leakage
clearance or dataset approval.

### Local Dataset Outputs

Directory:

`data/processed/stage11_provisional/`

The pipeline generates twelve local CSV files:

| Dataset | Predictor File | Target File | Metadata File |
|---|---|---|---|
| Complete | all_X_provisional.csv | all_y_provisional.csv | all_metadata_provisional.csv |
| Training | train_X_provisional.csv | train_y_provisional.csv | train_metadata_provisional.csv |
| Validation | validation_X_provisional.csv | validation_y_provisional.csv | validation_metadata_provisional.csv |
| Testing | test_X_provisional.csv | test_y_provisional.csv | test_metadata_provisional.csv |

All exported files are subject to content readback
verification and SHA-256 file hashing.

The predictor, target and metadata files must retain
their original row alignment. They must not be sorted
or filtered independently.

Record-level datasets are intended for local storage
and must not be committed to the GitHub repository.

### Final Aggregate Evidence

Generated in the local `reports/` directory:

- stage11_final_partition_governance.csv
- stage11_final_review_overlap.csv
- stage11_export_manifest.csv
- stage11_final_validation_checks.csv
- stage11_final_dataset_summary.csv

### Reproducibility

Run the prerequisite Stage 9D and Stage 10B scripts
to regenerate their required local outputs.

Execute Stage 11 from the project root:

```powershell
python scripts/11_provisional_modelling_dataset.py
```

The pipeline prepares provisional datasets and
validation reports without training a predictive model.

### Outstanding Dependencies

Before baseline model fitting:

- Obtain authoritative cleaned dataset approval.
- Verify historical scoring-time feature availability.
- Establish historical label availability.
- Resolve original pickup timestamp exceptions.
- Confirm numerical outliers and weight units.
- Approve service-level standardization.
- Validate timezone and daylight-saving assumptions.
- Investigate completed-shipment selection bias.
- Obtain formal model fitting authorization.

### Conclusion

Stage 11 has completed provisional historical
modelling dataset preparation, including feature
engineering, structural leakage validation,
chronological partitioning and local dataset export.

The dataset remains provisional.

No baseline or candidate predictive model has been
trained.




---

## Stage 12A — DA–DS Timestamp Reconciliation

**Date:** 14 December 2026

**Status:** Technical reconciliation completed; formal dataset approval pending.

### Objective

The objective of Stage 12A was to reconcile the Data Analyst
(DA) timestamp corrections with the Data Science (DS)
historical prediction labels and assess their implications
for the provisional modelling dataset.

This stage was conducted without modifying the historical
labels, adopting retrospectively corrected predictors or
training any predictive model.

### Python Script

`scripts/12a_da_ds_reconciliation.py`

### Input Data

- DA timestamp corrections v0.1
- Stage 9D corrected historical labels
- Stage 11 provisional modelling evidence
- Approved prediction target and scoring-point specification

The validated DA correction file contained 12 records
representing 12 unique shipments.

An earlier unverified 56-record file was retained separately
and excluded from this reconciliation.

### Methodology

The reconciliation was conducted through the following
activities:

1. Initial input and shipment identifier validation.
2. Detailed timestamp comparison.
3. Historical eligibility reconciliation.
4. Historical delivery outcome reconciliation.
5. Retrospective feature impact assessment.
6. Consolidated technical validation.
7. Final governance and modelling readiness review.

### Historical Eligibility and Outcome Reconciliation

| Metric | Result |
|---|---:|
| DA correction records | 12 |
| Unique corrected shipments | 12 |
| Previously eligible shipments | 7 |
| Newly recovered eligible shipments | 5 |
| Individual eligibility matches | 12 |
| Individual outcome matches | 12 |
| On-time corrected shipments | 7 |
| Late corrected shipments | 5 |

The five recovered late shipments were already included
in the Stage 9D corrected historical population.

Consequently, no additional shipments were inserted and
no historical prediction labels required modification
as a result of these 12 corrections.

### Timestamp-Dependent Feature Impact

| Feature | Compared | Changed | Unchanged |
|---|---:|---:|---:|
| Pickup_Hour | 12 | 12 | 0 |
| Pickup_DayOfWeek | 12 | 12 | 0 |
| Pickup_Month | 12 | 0 | 12 |
| Is_Weekend | 12 | 9 | 3 |
| Hours_Until_Deadline | 12 | 12 | 0 |
| Total | 60 | 45 | 15 |

A total of 45 out of 60 compared feature values changed,
representing a retrospective feature change rate of 75%.

The five original negative deadline-hour cases were
resolved retrospectively following timestamp correction.

However, retrospective correction does not establish
that corrected information was available at the original
pickup scoring point.

### Consolidated Technical Validation

| Validation Stage | Total | Passed | Failed |
|---|---:|---:|---:|
| Initial Validation | 8 | 8 | 0 |
| Timestamp Comparison | 8 | 8 | 0 |
| Eligibility Validation | 17 | 17 | 0 |
| Feature Impact | 13 | 13 | 0 |
| Total | 46 | 46 | 0 |

All 46 reported technical validation checks passed,
representing a 100% technical validation pass rate.

### Historical Modelling Population

The existing provisional historical modelling population
remains unchanged.

| Metric | Result |
|---|---:|
| Unique source shipments | 9,004 |
| Eligible historical shipments | 8,646 |
| Excluded shipments | 358 |
| On-time shipments | 7,097 |
| Late shipments | 1,549 |
| On-time rate | 82.08% |
| Late delivery rate | 17.92% |
| Provisional predictors | 10 |
| Historical labels modified | 0 |
| Models trained | 0 |

### Data Leakage Prevention

The retrospective timestamp corrections were assessed
separately from the Stage 11 provisional predictors.

Corrected pickup timestamps and derived feature values
were not adopted into the modelling dataset because
their historical scoring-time availability has not yet
been established.

The existing Stage 11 provisional dataset was retained
unchanged.

### Governance Decisions

| Governance Item | Status |
|---|---|
| DA–DS timestamp reconciliation | Technically reconciled |
| Historical eligibility reconciliation | Technically reconciled |
| Historical outcome reconciliation | Technically reconciled |
| Historical label revision | Not required for these 12 shipments |
| Retrospective feature impact | Assessed |
| Corrected predictor adoption | Pending approval |
| Stage 11 provisional dataset | Retain unchanged |
| Historical scoring-time availability | Pending |
| Authoritative cleaned dataset | Pending |
| Remaining timestamp exceptions | Pending |
| Numerical outlier validation | Pending |
| Timezone and DST validation | Pending |
| Chronological label availability | Pending |
| Completed shipment selection bias | Pending |
| Formal dataset approval | Pending |
| Baseline model training | Not authorised |

### Generated Evidence

Key local evidence files include:

- `stage12a_initial_validation_checks.csv`
- `stage12a_timestamp_comparison_summary.csv`
- `stage12a_timestamp_parse_summary.csv`
- `stage12a_eligibility_validation_checks.csv`
- `stage12a_feature_impact_summary.csv`
- `stage12a_feature_impact_population.csv`
- `stage12a_feature_impact_checks.csv`
- `stage12a_final_validation_summary.csv`
- `stage12a_final_governance_register.csv`

These reports are retained locally within the reports
directory. Record-level operational data must not be
committed to the GitHub repository.

### Reproducibility

Execute the reconciliation script from the project root
using the configured Python virtual environment:

```powershell
python scripts/12a_da_ds_reconciliation.py
```

The required local input files must be available before
execution.

### Conclusion

Stage 12A successfully reconciled the 12 DA timestamp
corrections against the existing DS historical labels.

All 46 reported technical validation checks passed.

The analysis confirmed that the five recovered late
shipments were already incorporated into the corrected
historical population of 8,646 eligible shipments.

Although the retrospective corrections resolved five
negative deadline-hour cases and changed 45 feature
values, corrected predictors have not been authorised
for modelling.

Formal dataset approval and scoring-time availability
validation remain outstanding.

No baseline or candidate predictive model has been
trained.

