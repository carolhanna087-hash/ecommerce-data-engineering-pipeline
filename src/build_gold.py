
import pandas as pd
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = BASE_DIR / "data" / "gold" / "sales_with_fx.parquet"

GOLD_DIR = BASE_DIR / "data" / "gold"
GOLD_DIR.mkdir(parents=True, exist_ok=True)


# 1. Read integrated data
df = pd.read_parquet(INPUT_FILE)

# Create month column
df["month"] = df["invoice_date"].dt.to_period("M").astype(str)

# Separate cancelled and non-cancelled transactions
sales_df = df[df["is_cancelled"] == False].copy()


# 2. Monthly Sales
monthly_sales = sales_df.groupby("month").agg(
    total_quantity=("quantity", "sum"),
    revenue_gbp=("revenue_gbp", "sum"),
    revenue_eur=("revenue_eur", "sum"),
    revenue_usd=("revenue_usd", "sum")
).reset_index()

monthly_sales.to_parquet(
    GOLD_DIR / "monthly_sales.parquet",
    index=False
)


# Top Products

# Exclude non-product transaction lines
non_product_codes = ["M", "DOT", "POST"]

products_df = sales_df[
    ~sales_df["stock_code"].astype("string").str.upper().isin(non_product_codes)
].copy()

top_products = products_df.groupby(
    ["stock_code", "description"]
).agg(
    total_quantity=("quantity", "sum"),
    revenue_gbp=("revenue_gbp", "sum"),
    revenue_eur=("revenue_eur", "sum"),
    revenue_usd=("revenue_usd", "sum")
).reset_index()

top_products = top_products.sort_values(
    "revenue_gbp",
    ascending=False
)

top_products.to_parquet(
    GOLD_DIR / "top_products.parquet",
    index=False
)

# 4. Country Sales
country_sales = sales_df.groupby("country").agg(
    total_invoices=("invoice", "nunique"),
    total_quantity=("quantity", "sum"),
    revenue_gbp=("revenue_gbp", "sum"),
    revenue_eur=("revenue_eur", "sum"),
    revenue_usd=("revenue_usd", "sum")
).reset_index()

country_sales = country_sales.sort_values(
    "total_invoices",
    ascending=False
)

country_sales.to_parquet(
    GOLD_DIR / "country_sales.parquet",
    index=False
)


# 5. Monthly Cancellations
monthly_cancellations = df.groupby("month").agg(
    total_invoices=("invoice", "nunique"),
    cancelled_invoices=(
        "invoice",
        lambda x: x[df.loc[x.index, "is_cancelled"]].nunique()
    )
).reset_index()

monthly_cancellations["cancellation_rate"] = (
    monthly_cancellations["cancelled_invoices"]
    / monthly_cancellations["total_invoices"]
) * 100

monthly_cancellations.to_parquet(
    GOLD_DIR / "monthly_cancellations.parquet",
    index=False
)


# 6. Print summary
print("========== GOLD LAYER SUMMARY ==========")

print("Monthly Sales rows:", len(monthly_sales))
print("Top Products rows:", len(top_products))
print("Country Sales rows:", len(country_sales))
print("Monthly Cancellations rows:", len(monthly_cancellations))

print("\nTop 5 countries by invoices:")
print(country_sales.head())

print("\nTop 5 products by GBP revenue:")
print(top_products.head())

print("\nSaved Gold tables successfully!")
