
import pandas as pd
import psycopg2
from psycopg2.extras import execute_values
from getpass import getpass

df = pd.read_parquet("data/gold/sales_with_fx.parquet")

conn = psycopg2.connect(
    host="localhost",
    database="ecommerce_dw",
    user="postgres",
    password=getpass("Enter PostgreSQL password: "),
    port="5433"
)

try:
    cur = conn.cursor()

    rows = [
        (sheet, int(source_row), i)
        for i, (sheet, source_row) in enumerate(
            df[["source_sheet", "source_row"]].itertuples(index=False, name=None),
            start=1
        )
    ]

    execute_values(
        cur,
        """
        UPDATE fact_sales AS f
        SET source_sheet = v.source_sheet,
            source_row = v.source_row
        FROM (VALUES %s) AS v(source_sheet, source_row, sales_key)
        WHERE f.sales_key = v.sales_key
        """,
        rows,
        page_size=5000
    )

    conn.commit()
    print("Backfill completed!")

except Exception as e:
    conn.rollback()
    print("ERROR:", e)

finally:
    conn.close()
