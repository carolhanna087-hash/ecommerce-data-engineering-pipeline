

import pandas as pd
from pathlib import Path

excel_path = Path(
    "data/bronze/online+retail+ii/online_retail_II.xlsx"
)

excel = pd.ExcelFile(excel_path)

for sheet in excel.sheet_names:
    df = pd.read_excel(
        excel,
        sheet_name=sheet,
        usecols=["Invoice"],
    )

    print("Sheet:", sheet)
    print("Total rows:", len(df))
    print("--------------------")

excel.close()
