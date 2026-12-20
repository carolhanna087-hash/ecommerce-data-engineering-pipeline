import csv
from pathlib import Path
from datetime import datetime

import matplotlib.pyplot as plt

# Project root
PROJECT_ROOT = Path(__file__).resolve().parents[1]

# Input CSV file
input_file = PROJECT_ROOT / "sql" / "results" / "01_monthly_revenue_results.csv"

# Output chart
output_file = PROJECT_ROOT / "sql" / "results" / "monthly_revenue.png"

dates = []
revenues = []

with open(input_file, "r", encoding="utf-8-sig") as file:
    reader = csv.DictReader(file)

    for row in reader:
        date = datetime(
            int(row["year"]),
            int(row["month"]),
            1
        )

        dates.append(date)
        revenues.append(float(row["monthly_revenue_gbp"]))

plt.figure(figsize=(14, 6))

plt.plot(
    dates,
    revenues,
    marker="o",
    linewidth=2
)

plt.title("Monthly Revenue Analysis", fontsize=16)
plt.xlabel("Month")
plt.ylabel("Revenue (GBP)")
plt.xticks(rotation=45)
plt.grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig(output_file, dpi=300)
plt.show()

print(f"Chart saved successfully: {output_file}") 