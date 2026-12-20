
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
GOLD_DIR = BASE_DIR / "data" / "gold"
SILVER_FILE = BASE_DIR / "data" / "silver" / "online_retail_clean.parquet"

# Read Gold tables
monthly_sales = pd.read_parquet(GOLD_DIR / "monthly_sales.parquet")
top_products = pd.read_parquet(GOLD_DIR / "top_products.parquet")
country_sales = pd.read_parquet(GOLD_DIR / "country_sales.parquet")
monthly_cancellations = pd.read_parquet(
    GOLD_DIR / "monthly_cancellations.parquet"
)
sales_with_fx = pd.read_parquet(GOLD_DIR / "sales_with_fx.parquet")
silver = pd.read_parquet(SILVER_FILE)

checks = {}

# 1. Check row count after Sales + FX integration
checks["Integration row count"] = (
    len(sales_with_fx) == len(silver)
)

# 2. Check missing exchange rates
checks["No missing FX rates"] = (
    sales_with_fx["gbp_to_eur"].notna().all()
    and sales_with_fx["gbp_to_usd"].notna().all()
)

# 3. Check monthly sales
checks["Monthly sales has unique months"] = (
    monthly_sales["month"].is_unique
)

# 4. Check country sales
checks["No missing countries"] = (
    country_sales["country"].notna().all()
)

# 5. Check product ranking
excluded_codes = ["M", "DOT", "POST"]

checks["Service codes excluded from top products"] = (
    not top_products["stock_code"].isin(excluded_codes).any()
)

# 6. Check cancellation rate
checks["Cancellation rate between 0 and 100"] = (
    monthly_cancellations["cancellation_rate"].between(0, 100).all()
)

# 7. Check required revenue columns
revenue_columns = [
    "revenue_gbp",
    "revenue_eur",
    "revenue_usd"
]

checks["No missing revenue values"] = (
    monthly_sales[revenue_columns].notna().all().all()
    and top_products[revenue_columns].notna().all().all()
    and country_sales[revenue_columns].notna().all().all()
)

# Print results
print("========== GOLD VALIDATION ==========")

for check_name, result in checks.items():
    status = "PASS" if result else "FAIL"
    print(f"{check_name}: {status}")

print("\n========== FINAL RESULT ==========")

if all(checks.values()):
    print("All Gold validation checks passed!")
else:
    print("Some checks failed. Please review the results.")
