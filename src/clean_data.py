
import pandas as pd
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent

BRONZE_FILE = (
    BASE_DIR
    / "data"
    / "bronze"
    / "online+retail+ii"
    / "online_retail_II.xlsx"
)

SILVER_DIR = BASE_DIR / "data" / "silver"
QUARANTINE_DIR = BASE_DIR / "data" / "quarantine"
LOGS_DIR = BASE_DIR / "logs"

SILVER_DIR.mkdir(parents=True, exist_ok=True)
QUARANTINE_DIR.mkdir(parents=True, exist_ok=True)
LOGS_DIR.mkdir(parents=True, exist_ok=True)


# Read Excel sheets
excel = pd.ExcelFile(BRONZE_FILE)

silver_frames = []
quarantine_frames = []
quality_results = []

total_rows = 0
total_missing_description = 0
total_missing_customer = 0

for sheet in excel.sheet_names:

    print(f"\nProcessing sheet: {sheet}")

    df = pd.read_excel(excel, sheet_name=sheet)

    original_columns = df.columns.tolist()

    total_rows += len(df)

    # Add source information
    df["source_sheet"] = sheet
    df["source_row"] = df.index + 2

    # Detect cancelled invoices
    df["is_cancelled"] = (
        df["Invoice"].astype(str).str.startswith("C")
    )

    # Track missing values
    total_missing_description += int(
        df["Description"].isna().sum()
    )

    total_missing_customer += int(
        df["Customer ID"].isna().sum()
    )

    # Data quality rules

    missing_invoice = df["Invoice"].isna()

    missing_stock_code = df["StockCode"].isna()

    missing_invoice_date = df["InvoiceDate"].isna()

    missing_quantity = df["Quantity"].isna()

    negative_price = df["Price"] < 0

    duplicate_rows = df[original_columns].duplicated(
        keep="first"
    )

    rules = [
        (missing_invoice, "missing_invoice"),
        (missing_stock_code, "missing_stock_code"),
        (missing_invoice_date, "missing_invoice_date"),
        (missing_quantity, "missing_quantity"),
        (negative_price, "negative_price"),
        (duplicate_rows, "exact_duplicate"),
    ]

    # Build quarantine reasons
    reasons = pd.Series("", index=df.index, dtype="object")

    for mask, reason in rules:

        reasons.loc[mask] = reasons.loc[mask].apply(
            lambda current: (
                f"{current}; {reason}" if current else reason
            )
        )

    quarantine_mask = reasons != ""

    # Save rejected rows
    rejected = df.loc[quarantine_mask].copy()

    rejected["quarantine_reason"] = reasons.loc[
        quarantine_mask
    ]

    quarantine_frames.append(rejected)

    # Keep valid rows
    clean = df.loc[~quarantine_mask].copy()

    # Fill missing descriptions
    clean["Description"] = clean["Description"].fillna(
        "Unknown"
    )

    # Standardize column names
    clean = clean.rename(
        columns={
            "Invoice": "invoice",
            "StockCode": "stock_code",
            "Description": "description",
            "Quantity": "quantity",
            "InvoiceDate": "invoice_date",
            "Price": "unit_price_gbp",
            "Customer ID": "customer_id",
            "Country": "country",
        }
    )

    clean["customer_id"] = pd.to_numeric(
        clean["customer_id"], errors="coerce"
    ).astype("Int64")

    silver_frames.append(clean)

    # Save quality metrics
    for mask, rule_name in rules:

        quality_results.append(
            {
                "sheet": sheet,
                "rule": rule_name,
                "failed_rows": int(mask.sum()),
            }
        )

    # Monitor missing values
    quality_results.extend(
        [
            {
                "sheet": sheet,
                "rule": "missing_description",
                "failed_rows": int(
                    df["Description"].isna().sum()
                ),
            },
            {
                "sheet": sheet,
                "rule": "missing_customer_id",
                "failed_rows": int(
                    df["Customer ID"].isna().sum()
                ),
            },
        ]
    )


excel.close()


# Combine both sheets
silver_df = pd.concat(silver_frames, ignore_index=True)

quarantine_df = pd.concat(
    quarantine_frames, ignore_index=True
)


# Standardize data types in Silver
text_columns = [
    "invoice",
    "stock_code",
    "description",
    "country",
    "source_sheet"
]

for col in text_columns:
    silver_df[col] = silver_df[col].astype("string")


# Standardize data types in Quarantine
quarantine_text_columns = [
    "Invoice",
    "StockCode",
    "Description",
    "Country",
    "source_sheet",
    "quarantine_reason"
]

for col in quarantine_text_columns:
    quarantine_df[col] = quarantine_df[col].astype("string")


# Save Silver data
silver_file = SILVER_DIR / "online_retail_clean.parquet"

silver_df.to_parquet(silver_file, index=False)


# Save Quarantine data
quarantine_file = (
    QUARANTINE_DIR / "online_retail_quarantine.parquet"
)

quarantine_df.to_parquet(
    quarantine_file, index=False
)


# Save data quality report
quality_report = pd.DataFrame(quality_results)

quality_report.to_csv(
    LOGS_DIR / "data_quality_report.csv",
    index=False
)


# Final summary
silver_cancelled = int(
    silver_df["is_cancelled"].sum()
)

silver_negative_quantity = int(
    (silver_df["quantity"] < 0).sum()
)

print("\n========== CLEANING SUMMARY ==========")

print(f"Original rows: {total_rows}")
print(f"Silver rows: {len(silver_df)}")
print(f"Quarantined rows: {len(quarantine_df)}")

print(f"Cancelled rows in Silver: {silver_cancelled}")

print(
    f"Negative quantity rows in Silver: "
    f"{silver_negative_quantity}"
)

print(f"Missing descriptions: {total_missing_description}")
print(f"Missing customer IDs: {total_missing_customer}")

print(
    f"Row count check: "
    f"{len(silver_df) + len(quarantine_df)}"
)

print("\nSaved files:")
print(silver_file)
print(quarantine_file)
print(LOGS_DIR / "data_quality_report.csv")

print("\nData cleaning completed successfully!")
