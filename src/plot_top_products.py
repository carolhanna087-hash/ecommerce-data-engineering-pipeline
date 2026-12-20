from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

PROJECT_ROOT = Path(__file__).resolve().parent.parent

input_file = PROJECT_ROOT / "sql" / "results" / "top_products.csv"
output_file = PROJECT_ROOT / "sql" / "results" / "top_products.png"

df = pd.read_csv(input_file)

df["product"] = df["stock_code"].astype(str) + " - " + df["description"].fillna("")

df = df.sort_values("total_revenue_gbp", ascending=True)

plt.figure(figsize=(12, 7))
plt.barh(df["product"], df["total_revenue_gbp"])

plt.xlabel("Revenue (GBP)")
plt.ylabel("Product")
plt.title("Top 10 Products by Revenue")

plt.tight_layout()
plt.savefig(output_file, dpi=300)
plt.show()

print(f"Chart saved successfully: {output_file}") 