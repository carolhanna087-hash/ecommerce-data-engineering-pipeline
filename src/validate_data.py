
import pandas as pd
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent

SILVER_FILE = BASE_DIR / "data" / "silver" / "online_retail_clean.parquet"

QUARANTINE_FILE = BASE_DIR / "data" / "quarantine" / "online_retail_quarantine.parquet"


# Read cleaned files
silver_df = pd.read_parquet(SILVER_FILE)
quarantine_df = pd.read_parquet(QUARANTINE_FILE)


print("========== DATA VALIDATION ==========")

# 1. Check total row count
expected_rows = 1067371

row_count_check = (
    len(silver_df) + len(quarantine_df) == expected_rows
)

print(
    f"1. Total row count: "
    f"{'PASS' if row_count_check else 'FAIL'}"
)


# 2. Check negative prices
negative_prices = (
    silver_df["unit_price_gbp"] < 0
).sum()

negative_price_check = negative_prices == 0

print(
    f"2. Negative prices in Silver: "
    f"{'PASS' if negative_price_check else 'FAIL'}"
)

print(f"   Found: {negative_prices}")


# 3. Check duplicate rows
business_columns = [
    "invoice",
    "stock_code",
    "description",
    "quantity",
    "invoice_date",
    "unit_price_gbp",
    "customer_id",
    "country"
]

duplicate_count = 0

for sheet in silver_df["source_sheet"].unique():

    sheet_data = silver_df[
        silver_df["source_sheet"] == sheet
    ]

    duplicate_count += sheet_data.duplicated(
        subset=business_columns
    ).sum()

duplicate_check = duplicate_count == 0

print(
    f"3. Duplicate rows in Silver: "
    f"{'PASS' if duplicate_check else 'FAIL'}"
)

print(f"   Found: {duplicate_count}")


# 4. Check required columns
required_columns = [
    "invoice",
    "stock_code",
    "invoice_date",
    "quantity"
]

missing_required = silver_df[
    required_columns
].isna().sum().sum()

required_check = missing_required == 0

print(
    f"4. Missing required values: "
    f"{'PASS' if required_check else 'FAIL'}"
)

print(f"   Found: {missing_required}")


# 5. Check missing descriptions
missing_descriptions = (
    silver_df["description"].isna().sum()
)

description_check = missing_descriptions == 0

print(
    f"5. Missing descriptions: "
    f"{'PASS' if description_check else 'FAIL'}"
)

print(f"   Found: {missing_descriptions}")


# 6. Check quarantine reasons
missing_reasons = (
    quarantine_df["quarantine_reason"].isna().sum()
)

quarantine_check = missing_reasons == 0

print(
    f"6. Quarantine reasons: "
    f"{'PASS' if quarantine_check else 'FAIL'}"
)

print(f"   Found: {missing_reasons}")


# Final result
all_checks = [
    row_count_check,
    negative_price_check,
    duplicate_check,
    required_check,
    description_check,
    quarantine_check
]

print("\n========== FINAL RESULT ==========")

if all(all_checks):
    print("All validation checks passed!")
else:
    print("Some validation checks failed. Please review the results.")
