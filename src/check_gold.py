import pandas as pd

df = pd.read_parquet("data/gold/sales_with_fx.parquet")

print("========== BASIC INFORMATION ==========")

print("Shape:", df.shape)

print("\nColumns:")
print(df.columns.tolist())

print("\nData Types:")
print(df.dtypes)

print("\nFirst 5 Rows:")
print(df.head().to_string())


print("\n========== EXTRA VALIDATION ==========")

print("Unique Invoices:", df["invoice"].nunique())

print("Unique Products:", df["stock_code"].nunique())

print("Unique Customers:", df["customer_id"].nunique())

print("Missing Customers:", df["customer_id"].isna().sum())

print("Cancelled Rows:", df["is_cancelled"].sum())

print("Negative Quantity:", (df["quantity"] < 0).sum())

print("Negative Revenue:", (df["revenue_gbp"] < 0).sum())

print("Duplicate Source Rows:",
      df.duplicated(["source_sheet", "source_row"]).sum())

print("\nDate Range:")
print(df["invoice_date"].min())
print(df["invoice_date"].max())

