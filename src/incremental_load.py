
import pandas as pd
import psycopg2
from psycopg2.extras import execute_values
import os


# ==========================================
# 1. READ GOLD DATA
# ==========================================

df = pd.read_parquet("data/gold/sales_with_fx.parquet")

print("Source records:", len(df))


# ==========================================
# 2. HELPER FUNCTIONS
# ==========================================

def clean(value):
    if pd.isna(value):
        return None

    if hasattr(value, "item"):
        value = value.item()

    return value


def insert_data(cur, query, rows):
    if rows:
        execute_values(cur, query, rows, page_size=5000)


def require_mapping(mapping, value, column_name):
    key = mapping.get(value)

    if key is None:
        raise ValueError(
            f"Missing mapping for {column_name}: {value}"
        )

    return key


# ==========================================
# 3. VALIDATE SOURCE KEYS
# ==========================================

if df["source_sheet"].isna().any():
    raise ValueError("source_sheet contains missing values!")

if df["source_row"].isna().any():
    raise ValueError("source_row contains missing values!")

source_rows = pd.to_numeric(
    df["source_row"],
    errors="coerce"
)

if source_rows.isna().any():
    raise ValueError("source_row contains invalid values!")

if (source_rows % 1 != 0).any():
    raise ValueError("source_row must contain integer values!")

df["source_row"] = source_rows.astype("int64")
df["source_sheet"] = df["source_sheet"].astype(str)

if df["source_sheet"].str.strip().eq("").any():
    raise ValueError("source_sheet contains empty values!")

if df.duplicated(
    subset=["source_sheet", "source_row"]
).any():
    raise ValueError("Duplicate source keys found!")

if df["invoice"].isna().any():
    raise ValueError("invoice contains missing values!")

print("Source keys validation: PASSED")


# ==========================================
# 4. CONVERT DATE COLUMNS
# ==========================================

df["sales_date"] = pd.to_datetime(
    df["sales_date"]
).dt.date

df["fx_date"] = pd.to_datetime(
    df["fx_date"]
).dt.date

df["invoice_date"] = pd.to_datetime(
    df["invoice_date"]
)


# ==========================================
# 5. CONNECT TO POSTGRESQL
# ==========================================

conn = psycopg2.connect(
    host=os.getenv("DB_HOST", "host.docker.internal"),
    database="ecommerce_dw",
    user="postgres",
    password=os.getenv("DB_PASSWORD"),
    port="5432"
)

try:

    cur = conn.cursor()

    # ======================================
    # 6. IDENTIFY NEW SALES
    # ======================================

    # Read the current watermark for each source sheet.
    cur.execute("""
        SELECT source_sheet, last_source_row
        FROM etl_watermarks
    """)
    watermark_map = {
        sheet: int(last_row)
        for sheet, last_row in cur.fetchall()
    }

    # Keep the stable source key as the final protection against duplicates.
    cur.execute("""
        SELECT source_sheet, source_row
        FROM fact_sales
    """)
    existing_keys = set(cur.fetchall())

    # Use the watermark to identify rows beyond the last processed position.
    # Also check older rows against fact_sales so late-arriving rows are not lost.
    new_mask = []
    for sheet, row in zip(df["source_sheet"], df["source_row"]):
        source_key = (sheet, int(row))
        last_source_row = watermark_map.get(sheet, 0)
        is_after_watermark = int(row) > last_source_row
        is_missing_from_fact = source_key not in existing_keys
        new_mask.append(is_after_watermark or is_missing_from_fact)

    candidate_df = df.loc[new_mask].copy()

    # Anti-join candidates with fact_sales. This also protects against reruns.
    new_mask = [
        (sheet, int(row)) not in existing_keys
        for sheet, row in zip(
            candidate_df["source_sheet"],
            candidate_df["source_row"]
        )
    ]
    new_df = candidate_df.loc[new_mask].copy()

    print("Existing records:", len(existing_keys))
    print("Rows after watermark / backfill check:", len(candidate_df))
    print("New records:", len(new_df))

    if new_df.empty:

        print("No new records. Database is already up to date.")

    else:

        # ==================================
        # 7. DIM COUNTRY
        # ==================================

        countries = sorted(
            new_df["country"].dropna().unique()
        )

        country_rows = [
            (str(country),)
            for country in countries
        ]

        insert_data(
            cur,
            """
            INSERT INTO dim_country (country_name)
            VALUES %s
            ON CONFLICT (country_name) DO NOTHING
            """,
            country_rows
        )

        cur.execute("""
            SELECT country_key, country_name
            FROM dim_country
        """)

        country_map = {
            name: key
            for key, name in cur.fetchall()
        }


        # ==================================
        # 8. DIM CUSTOMER
        # ==================================

        customers = sorted(
            new_df["customer_id"].dropna().unique()
        )

        customer_rows = [
            (int(customer),)
            for customer in customers
        ]

        insert_data(
            cur,
            """
            INSERT INTO dim_customer (customer_id)
            VALUES %s
            ON CONFLICT (customer_id) DO NOTHING
            """,
            customer_rows
        )

        cur.execute("""
            SELECT customer_key, customer_id
            FROM dim_customer
        """)

        customer_map = {
            customer_id: customer_key
            for customer_key, customer_id in cur.fetchall()
        }

        if -1 not in customer_map:
            raise ValueError(
                "Unknown Customer (-1) is missing!"
            )

        unknown_customer_key = customer_map[-1]


        # ==================================
        # 9. DIM PRODUCT
        # ==================================

        products = (
            new_df[["stock_code", "description"]]
            .dropna(subset=["stock_code"])
            .drop_duplicates(subset=["stock_code"])
        )

        product_rows = [
            (
                str(row.stock_code),
                clean(row.description)
            )
            for row in products.itertuples(index=False)
        ]

        insert_data(
            cur,
            """
            INSERT INTO dim_product (stock_code, description)
            VALUES %s
            ON CONFLICT (stock_code) DO NOTHING
            """,
            product_rows
        )

        cur.execute("""
            SELECT product_key, stock_code
            FROM dim_product
        """)

        product_map = {
            code: key
            for key, code in cur.fetchall()
        }


        # ==================================
        # 10. DIM DATE
        # ==================================

        dates = sorted(
            new_df["sales_date"].dropna().unique()
        )

        date_rows = [
            (
                int(d.strftime("%Y%m%d")),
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
            """
            INSERT INTO dim_date
            (
                date_key,
                full_date,
                year,
                quarter,
                month,
                month_name,
                day,
                day_name
            )
            VALUES %s
            ON CONFLICT (full_date) DO NOTHING
            """,
            date_rows
        )

        cur.execute("""
            SELECT date_key, full_date
            FROM dim_date
        """)

        date_map = {
            full_date: date_key
            for date_key, full_date in cur.fetchall()
        }


        # ==================================
        # 11. DIM EXCHANGE RATE
        # ==================================

        fx = (
            new_df[
                ["fx_date", "gbp_to_eur", "gbp_to_usd"]
            ]
            .dropna(subset=["fx_date"])
            .drop_duplicates(subset=["fx_date"])
        )

        fx_rows = [
            (
                row.fx_date,
                clean(row.gbp_to_eur),
                clean(row.gbp_to_usd)
            )
            for row in fx.itertuples(index=False)
        ]

        insert_data(
            cur,
            """
            INSERT INTO dim_exchange_rate
            (
                fx_date,
                gbp_to_eur,
                gbp_to_usd
            )
            VALUES %s
            ON CONFLICT (fx_date) DO NOTHING
            """,
            fx_rows
        )

        cur.execute("""
            SELECT fx_key, fx_date
            FROM dim_exchange_rate
        """)

        fx_map = {
            fx_date: fx_key
            for fx_key, fx_date in cur.fetchall()
        }


        # ==================================
        # 12. FACT SALES
        # ==================================

        fact_rows = []

        for row in new_df.itertuples(index=False):

            # Customer mapping
            customer_id = clean(row.customer_id)

            if customer_id is None:

                customer_key = unknown_customer_key

            else:

                customer_key = require_mapping(
                    customer_map,
                    int(customer_id),
                    "customer_id"
                )

            # Product mapping
            stock_code = clean(row.stock_code)

            if stock_code is None:
                product_key = None
            else:
                product_key = require_mapping(
                    product_map,
                    str(stock_code),
                    "stock_code"
                )

            # Country mapping
            country = clean(row.country)

            if country is None:
                country_key = None
            else:
                country_key = require_mapping(
                    country_map,
                    str(country),
                    "country"
                )

            # Date mapping
            sales_date = clean(row.sales_date)

            if sales_date is None:
                date_key = None
            else:
                date_key = require_mapping(
                    date_map,
                    sales_date,
                    "sales_date"
                )

            # Exchange rate mapping
            fx_date = clean(row.fx_date)

            if fx_date is None:
                fx_key = None
            else:
                fx_key = require_mapping(
                    fx_map,
                    fx_date,
                    "fx_date"
                )

            fact_rows.append((
                str(row.invoice),
                date_key,
                product_key,
                customer_key,
                country_key,
                fx_key,
                clean(row.invoice_date),
                clean(row.quantity),
                clean(row.unit_price_gbp),
                clean(row.revenue_gbp),
                clean(row.revenue_eur),
                clean(row.revenue_usd),
                clean(row.is_cancelled),
                row.source_sheet,
                int(row.source_row)
            ))

        insert_data(
            cur,
            """
            INSERT INTO fact_sales
            (
                invoice,
                date_key,
                product_key,
                customer_key,
                country_key,
                fx_key,
                invoice_date,
                quantity,
                unit_price_gbp,
                revenue_gbp,
                revenue_eur,
                revenue_usd,
                is_cancelled,
                source_sheet,
                source_row
            )
            VALUES %s
            ON CONFLICT (source_sheet, source_row) DO NOTHING
            """,
            fact_rows
        )


    # ======================================
    # 13. UPDATE WATERMARKS
    # ======================================

    # Advance each sheet watermark to the highest source_row present in Gold.
    # This runs in the same transaction as the inserts, so failures roll back both.
    watermark_rows = (
        df.groupby("source_sheet", as_index=False)["source_row"]
        .max()
    )

    for row in watermark_rows.itertuples(index=False):
        cur.execute("""
            INSERT INTO etl_watermarks
                (source_sheet, last_source_row, updated_at)
            VALUES (%s, %s, CURRENT_TIMESTAMP)
            ON CONFLICT (source_sheet)
            DO UPDATE SET
                last_source_row = GREATEST(
                    etl_watermarks.last_source_row,
                    EXCLUDED.last_source_row
                ),
                updated_at = CURRENT_TIMESTAMP
        """, (row.source_sheet, int(row.source_row)))

    # ======================================
    # 14. COMMIT
    # ======================================

    conn.commit()

    print("\nINCREMENTAL LOADING COMPLETED!")

    for table in [
        "dim_country",
        "dim_customer",
        "dim_product",
        "dim_date",
        "dim_exchange_rate",
        "fact_sales"
    ]:

        cur.execute(
            f"SELECT COUNT(*) FROM {table}"
        )

        print(table, ":", cur.fetchone()[0])


except Exception as e:

    conn.rollback()

    print("\nERROR:", e)
    print("All changes in this run have been rolled back.")

finally:

    conn.close()
