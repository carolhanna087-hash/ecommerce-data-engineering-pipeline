from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

PROJECT_ROOT = Path(__file__).resolve().parent.parent

input_file = PROJECT_ROOT / "sql" / "results" / "04_cancellation_rate_results.csv"
output_file = PROJECT_ROOT / "sql" / "results" / "cancellation_rate.png"

df = pd.read_csv(input_file)
row = df.iloc[0]

labels = ["Completed", "Cancelled"]
values = [
    row["completed_records"],
    row["cancelled_records"]
]

plt.figure(figsize=(8, 6))
plt.pie(
    values,
    labels=labels,
    autopct="%1.2f%%",
    startangle=90
)

plt.title("Cancellation Rate")
plt.tight_layout()
plt.savefig(output_file, dpi=300)
plt.show()
 
print(f"Chart saved successfully: {output_file}") 
