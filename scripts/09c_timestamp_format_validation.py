from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
REPORT_DIR = ROOT / "reports"

REPORT_DIR.mkdir(parents=True, exist_ok=True)

datasets = {
    "Shipments.csv": [
        "Pickup_DateTime",
        "Promised_Delivery_Date",
        "Delivery_DateTime"
    ],
    "Scan_Events.csv": [
        "Event_DateTime"
    ]
}

results = []

for filename, columns in datasets.items():

    df = pd.read_csv(RAW_DIR / filename)

    for column in columns:

        s = df[column].astype("string").str.strip()

        missing = s.isna() | s.eq("").fillna(False)

        iso = s.str.match(
            r"^\d{4}-\d{2}-\d{2}(?:\s|T|$)",
            na=False
        )

        dotted = s.str.match(
            r"^\d{4}\.\d{2}\.\d{2}(?:\s|$)",
            na=False
        )

        slash = s.str.match(
            r"^\d{1,2}/\d{1,2}/\d{4}(?:\s|$)",
            na=False
        )

        named_month = s.str.match(
            r"^[A-Za-z]{3,9}\s+\d{1,2},?\s+\d{4}",
            na=False
        )

        parts = s.str.extract(
            r"^(\d{1,2})/(\d{1,2})/\d{4}(?:\s|$)"
        )

        first = pd.to_numeric(
            parts[0], errors="coerce"
        )

        second = pd.to_numeric(
            parts[1], errors="coerce"
        )

        ambiguous = (
            slash
            & first.between(1, 12)
            & second.between(1, 12)
            & first.ne(second)
        )

        day_first_only = (
            slash
            & first.between(13, 31)
            & second.between(1, 12)
        )

        month_first_only = (
            slash
            & first.between(1, 12)
            & second.between(13, 31)
        )

        other = ~(
            missing | iso | dotted
            | slash | named_month
        )

        results.append({
            "Dataset": filename,
            "Column": column,
            "Total_Records": len(s),
            "Missing": int(missing.sum()),
            "ISO_Format": int(iso.sum()),
            "Dotted_Year_First": int(dotted.sum()),
            "Slash_Format": int(slash.sum()),
            "Named_Month": int(named_month.sum()),
            "Ambiguous_Slash": int(ambiguous.sum()),
            "Day_First_Only": int(day_first_only.sum()),
            "Month_First_Only": int(month_first_only.sum()),
            "Other_Format": int(other.sum())
        })

        print("\n" + "=" * 60)
        print(filename, "-", column)
        print("Ambiguous slash dates:", ambiguous.sum())
        print("Day-first evidence:", day_first_only.sum())
        print("Month-first evidence:", month_first_only.sum())

        print("\nAmbiguous examples:")
        print(s[ambiguous].head(5).to_string(index=False))

        print("\nOther format examples:")
        print(s[other].head(5).to_string(index=False))


report = pd.DataFrame(results)

output = REPORT_DIR / "timestamp_format_validation.csv"

report.to_csv(output, index=False)

print("\nTIMESTAMP FORMAT VALIDATION SUMMARY")
print("=" * 60)
print(report.to_string(index=False))

print("\nReport generated:", output)
print("No raw data has been modified.")
print("Date conventions require DA confirmation.")