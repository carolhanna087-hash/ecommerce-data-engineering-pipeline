from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

PROJECT_ROOT = Path(__file__).resolve().parent.parent

input_file = PROJECT_ROOT / "sql" / "results" / "05_currency_revenue_results.csv"
output_file = PROJECT_ROOT / "sql" / "results" / "currency_revenue.png"

df = pd.read_csv(input_file)

plt.figure(figsize=(9, 6))
plt.bar(df["currency"], df["revenue"])

plt.xlabel("Currency")
plt.ylabel("Revenue")
plt.title("Revenue by Currency")

plt.tight_layout()
plt.savefig(output_file, dpi=300)
plt.show()

print(f"Chart saved successfully: {output_file}") 