
import pandas as pd
import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

SILVER_FILE = BASE_DIR / "data" / "silver" / "online_retail_clean.parquet"
FX_FILE = BASE_DIR / "data" / "bronze" / "exchange_rates.json"

# Read sales data
sales_df = pd.read_parquet(SILVER_FILE)

# Read exchange rates
with open(FX_FILE, "r", encoding="utf-8") as file:
    fx_data = json.load(file)

# Get unique sales dates
sales_dates = pd.to_datetime(
    sales_df["invoice_date"]
).dt.date.unique()

# Get available FX dates
fx_dates = set(fx_data["rates"].keys())

# Find sales dates without an exact FX date
missing_fx_dates = [
    date for date in sales_dates
    if date.strftime("%Y-%m-%d") not in fx_dates
]

print("========== FX COVERAGE CHECK ==========")

print(f"Unique sales dates: {len(sales_dates)}")
print(f"Available FX dates: {len(fx_dates)}")

print(f"Sales dates without exact FX rate: {len(missing_fx_dates)}")

print("\nFirst 10 dates without exact FX rate:")

for date in sorted(missing_fx_dates)[:10]:
    print(date)

print("\nFX coverage check completed!")
