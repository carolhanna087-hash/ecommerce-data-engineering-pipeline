
import pandas as pd
from pathlib import Path

# Excel file path
excel_path = Path(
    "data/bronze/online+retail+ii/online_retail_II.xlsx"
)

# Open Excel file
excel = pd.ExcelFile(excel_path)

# Process each sheet
for sheet in excel.sheet_names:

    print("\nSheet:", sheet)

    # Read sheet data
    df = pd.read_excel(excel, sheet_name=sheet)

    # Total rows
    print("\nTotal rows:", len(df))

    # Missing values
    print("\nMissing values:")
    print(df.isnull().sum())

    # Data types
    print("\nData types:")
    print(df.dtypes)

    # Numeric statistics
    print("\nNumeric statistics:")
    print(df[["Quantity", "Price"]].describe())

    # Check cancelled invoices
    cancelled = df["Invoice"].astype(str).str.startswith("C")

    print("\nCancelled invoices:")
    print(cancelled.sum())

    # Check negative quantities
    negative_quantity = df["Quantity"] < 0

    print("\nNegative quantities:")
    print(negative_quantity.sum())

    print("\nNegative quantity in cancelled invoices:")
    print((negative_quantity & cancelled).sum())

    print("\nNegative quantity in non-cancelled invoices:")
    print((negative_quantity & ~cancelled).sum())

    # Check negative prices
    negative_price = df["Price"] < 0

    print("\nNegative prices:")
    print(negative_price.sum())

    print("\nRows with negative prices:")
    print(
        df.loc[
            negative_price,
            ["Invoice", "StockCode", "Description",
             "Quantity", "Price", "Country"]
        ].head(10)
    )

    # Check duplicate rows
    duplicate_mask = df.duplicated(keep=False)

    print("\nDuplicate rows involved:")
    print(duplicate_mask.sum())

    print("\nExtra duplicate occurrences:")
    print(df.duplicated().sum())

    # Check duplicates in cancelled invoices
    print("\nDuplicate rows in cancelled invoices:")
    print((duplicate_mask & cancelled).sum())

    # Display duplicate examples
    print("\nDuplicate examples:")
    print(
        df.loc[
            duplicate_mask,
            ["Invoice", "StockCode", "Description",
             "Quantity", "InvoiceDate", "Price",
             "Customer ID", "Country"]
        ].head(10)
    )

    print("\n" + "=" * 50)

# Close Excel file
excel.close()
