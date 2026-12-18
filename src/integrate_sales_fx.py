
import pandas as pd
import json
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent

SILVER_FILE = BASE_DIR / "data" / "silver" / "online_retail_clean.parquet"
FX_FILE = BASE_DIR / "data" / "bronze" / "exchange_rates.json"

GOLD_DIR = BASE_DIR / "data" / "gold"
GOLD_DIR.mkdir(parents=True, exist_ok=True)


# 1. Read Silver data
sales_df = pd.read_parquet(SILVER_FILE)

# 2. Read Exchange Rates
with open(FX_FILE, "r", encoding="utf-8") as file:
    fx_data = json.load(file)


# 3. Prepare Exchange Rates DataFrame
fx_df = pd.DataFrame.from_dict(
    fx_data["rates"],
    orient="index"
)

fx_df = fx_df.reset_index()

fx_df = fx_df.rename(
    columns={
        "index": "fx_date",
        "EUR": "gbp_to_eur",
        "USD": "gbp_to_usd"
    }
)

fx_df["fx_date"] = pd.to_datetime(
    fx_df["fx_date"]
)

fx_df = fx_df.sort_values("fx_date")


# 4. Prepare Sales dates
sales_df["invoice_date"] = pd.to_datetime(
    sales_df["invoice_date"]
)

sales_df["sales_date"] = (
    sales_df["invoice_date"].dt.normalize()
)

sales_df = sales_df.sort_values("sales_date")


# 5. Merge Sales with the last available FX rate
merged_df = pd.merge_asof(
    sales_df,
    fx_df,
    left_on="sales_date",
    right_on="fx_date",
    direction="backward"
)


# 6. Calculate Revenue in GBP
merged_df["revenue_gbp"] = (
    merged_df["quantity"] *
    merged_df["unit_price_gbp"]
)


# 7. Convert Revenue to EUR and USD
merged_df["revenue_eur"] = (
    merged_df["revenue_gbp"] *
    merged_df["gbp_to_eur"]
)

merged_df["revenue_usd"] = (
    merged_df["revenue_gbp"] *
    merged_df["gbp_to_usd"]
)


# 8. Calculate the difference between sales date and FX date
merged_df["fx_days_difference"] = (
    merged_df["sales_date"] - merged_df["fx_date"]
).dt.days


# 9. Save integrated data
output_file = GOLD_DIR / "sales_with_fx.parquet"

merged_df.to_parquet(
    output_file,
    index=False
)


# 10. Print summary
print("========== SALES + FX INTEGRATION ==========")

print(f"Original Silver rows: {len(sales_df)}")
print(f"Integrated rows: {len(merged_df)}")

print(
    "Missing EUR rates:",
    merged_df["gbp_to_eur"].isna().sum()
)

print(
    "Missing USD rates:",
    merged_df["gbp_to_usd"].isna().sum()
)

print(
    "Rows using previous FX date:",
    (merged_df["fx_days_difference"] > 0).sum()
)

print(
    "Maximum FX date difference:",
    merged_df["fx_days_difference"].max(),
    "days"
)

print("\nSaved file:")
print(output_file)

print("\nIntegration completed successfully!")
