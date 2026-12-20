import pandas as pd
import psycopg2
from psycopg2.extras import execute_values
from getpass import getpass

# 1. Read Gold data
df = pd.read_parquet("data/gold/sales_with_fx.parquet")

# Convert missing values
def clean(value):
    if pd.isna(value):
        return None
    if hasattr(value, "item"):
        value = value.item()
    return value

def insert_data(cur, query, rows):
    if rows:
        execute_values(cur, query, rows, page_size=5000)

# 2. Connect to PostgreSQL
conn = psycopg2.connect(
    host="localhost",
    database="ecommerce_dw",
    user="postgres",
    password=getpass("Enter PostgreSQL password: "),
    port="5433"
)

try:
    cur = conn.cursor()

    # Tables are currently empty, so prepare them for loading
    cur.execute("""
        TRUNCATE TABLE
        fact_sales,
        dim_customer,
        dim_product,
        dim_date,
        dim_country,
        dim_exchange_rate
        RESTART IDENTITY CASCADE;
    """)

    # 3. DIM COUNTRY
    countries = sorted(df["country"].dropna().unique())

    country_map = {
        country: i + 1
        for i, country in enumerate(countries)
    }

    insert_data(
        cur,
        "INSERT INTO dim_country (country_key, country_name) VALUES %s",
        [(country_map[c], c) for c in countries]
    )

    # 4. DIM CUSTOMER
    customers = sorted(df["customer_id"].dropna().unique())

    customer_map = {
        customer: i + 1
        for i, customer in enumerate(customers)
    }

    insert_data(
        cur,
        "INSERT INTO dim_customer (customer_key, customer_id) VALUES %s",
        [(customer_map[c], int(c)) for c in customers]
    )

    # 5. DIM PRODUCT
    products = (
        df[["stock_code", "description"]]
        .dropna(subset=["stock_code"])
        .drop_duplicates(subset=["stock_code"])
    )

    product_map = {
        code: i + 1
        for i, code in enumerate(products["stock_code"])
    }

    product_rows = [
        (product_map[row.stock_code], str(row.stock_code),
         clean(row.description))
        for row in products.itertuples(index=False)
    ]

    insert_data(
        cur,
        """INSERT INTO dim_product
        (product_key, stock_code, description) VALUES %s""",
        product_rows
    )

    # 6. DIM DATE
    dates = pd.to_datetime(df["sales_date"]).dropna().dt.date.unique()
    dates = sorted(dates)

    date_map = {
        d: int(d.strftime("%Y%m%d"))
        for d in dates
    }

    date_rows = [
        (
            date_map[d],
            d,
            d.year,
            (d.month - 1) // 3 + 1,
            d.month,
            d.strftime("%B"),
            d.day,
            d.strftime("%A")
        )
        for d in dates
    ]

    insert_data(
        cur,
        """INSERT INTO dim_date
        (date_key, full_date, year, quarter, month,
         month_name, day, day_name) VALUES %s""",
        date_rows
    )

    # 7. DIM EXCHANGE RATE
    fx = (
        df[["fx_date", "gbp_to_eur", "gbp_to_usd"]]
        .dropna(subset=["fx_date"])
        .drop_duplicates(subset=["fx_date"])
        .sort_values("fx_date")
    )

    fx_map = {
        d: i + 1
        for i, d in enumerate(fx["fx_date"])
    }

    fx_rows = [
        (
            fx_map[row.fx_date],
            row.fx_date,
            clean(row.gbp_to_eur),
            clean(row.gbp_to_usd)
        )
        for row in fx.itertuples(index=False)
    ]

    insert_data(
        cur,
        """INSERT INTO dim_exchange_rate
        (fx_key, fx_date, gbp_to_eur, gbp_to_usd) VALUES %s""",
        fx_rows
    )

    # 8. FACT SALES
    df["sales_date"] = pd.to_datetime(df["sales_date"]).dt.date
    df["fx_date"] = pd.to_datetime(df["fx_date"]).dt.date
    df["invoice_date"] = pd.to_datetime(df["invoice_date"])

    fact_rows = []

    for i, row in enumerate(df.itertuples(index=False), start=1):

        fact_rows.append((
            i,
            str(row.invoice),
            date_map.get(row.sales_date),
            product_map.get(row.stock_code),
            customer_map.get(clean(row.customer_id)),
            country_map.get(row.country),
            fx_map.get(row.fx_date),
            clean(row.invoice_date),
            clean(row.quantity),
            clean(row.unit_price_gbp),
            clean(row.revenue_gbp),
            clean(row.revenue_eur),
            clean(row.revenue_usd),
            clean(row.is_cancelled)
        ))

        if len(fact_rows) == 5000:
            insert_data(
                cur,
                """INSERT INTO fact_sales
                (sales_key, invoice, date_key, product_key,
                 customer_key, country_key, fx_key, invoice_date,
                 quantity, unit_price_gbp, revenue_gbp,
                 revenue_eur, revenue_usd, is_cancelled)
                VALUES %s""",
                fact_rows
            )
            fact_rows = []

    if fact_rows:
        insert_data(
            cur,
            """INSERT INTO fact_sales
            (sales_key, invoice, date_key, product_key,
             customer_key, country_key, fx_key, invoice_date,
             quantity, unit_price_gbp, revenue_gbp,
             revenue_eur, revenue_usd, is_cancelled)
            VALUES %s""",
            fact_rows
        )

    conn.commit()

    print("DATA LOADED SUCCESSFULLY!")

    for table in [
        "dim_country",
        "dim_customer",
        "dim_date",
        "dim_exchange_rate",
        "dim_product",
        "fact_sales"
    ]:
        cur.execute(f"SELECT COUNT(*) FROM {table}")
        print(table, ":", cur.fetchone()[0])

except Exception as e:
    conn.rollback()
    print("ERROR:", e)

finally:
    conn.close()