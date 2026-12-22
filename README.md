# E-Commerce Data Engineering Pipeline

## 1. Project Overview

This project builds an end-to-end Data Engineering pipeline using the **UCI Online Retail II** dataset and historical currency exchange rates from the **Frankfurter API**.

The project processes e-commerce transaction data, performs data cleaning and validation, integrates historical exchange rates, and generates analytical datasets to support business decision-making.

The pipeline follows the **Medallion Architecture**:

- **Bronze Layer:** Raw data ingestion.
- **Silver Layer:** Data cleaning and quality checks.
- **Gold Layer:** Business-level aggregations and analytical datasets.

The project also uses PostgreSQL for data warehousing and Apache Airflow for pipeline orchestration.

## 2. Business Questions

The project aims to answer the following questions:

1. What are the monthly sales and revenue trends?
2. Which products generate the highest revenue?
3. Which countries generate the highest revenue?
4. What is the cancellation rate?
5. How does revenue compare across GBP, EUR, and USD?

Revenue is calculated in GBP, EUR, and USD.

## 3. Data Sources

### 3.1 Online Retail II Dataset

- **Source:** UCI Machine Learning Repository
- **Dataset:** Online Retail II
- **Format:** Excel
- **Period:** December 2009 – December 2011
- **Original records:** 1,067,371

Dataset link:

https://archive.ics.uci.edu/dataset/502/online+retail+ii

### 3.2 Historical Exchange Rates

- **Source:** Frankfurter API
- **Base currency:** GBP
- **Target currencies:** EUR and USD
- **Period:** December 2009 – December 2011

API endpoint:

https://api.frankfurter.dev/v1/2009-12-01..2011-12-09?base=GBP&symbols=EUR,USD

Exchange rates are used as historical reference rates, not necessarily the actual exchange rates applied to individual transactions.

## 4. Project Architecture

The project follows a Medallion Architecture.

### 4.1 Bronze Layer – Raw Data Ingestion

The Bronze layer stores the original source data without applying cleaning transformations.

It includes:

- Online Retail II Excel dataset.
- Historical exchange rates JSON file.

The ingestion script downloads the source datasets and stores them locally.

### 4.2 Silver Layer – Data Cleaning

The Silver layer contains cleaned and standardized transaction data.

Main transformations:

- Removed exact duplicate records.
- Quarantined records with negative prices.
- Quarantined records with missing required values.
- Standardized column names and data types.
- Replaced missing product descriptions with "Unknown".
- Preserved missing Customer IDs for sales analysis.
- Identified cancelled invoices using invoice numbers starting with "C".
- Preserved negative quantities to represent returns.

### 4.3 Quarantine Layer

Invalid records are stored separately instead of being permanently deleted.

Each quarantined record includes the reason or reasons for rejection.

This makes data quality issues traceable.

### 4.4 Gold Layer – Business Analytics

The Gold layer contains datasets ready for business analysis.

| Dataset | Description |
|---|---|
| sales_with_fx | Transaction-level sales integrated with exchange rates |
| monthly_sales | Monthly sales and revenue |
| top_products | Products ranked by revenue |
| country_sales | Sales aggregated by country |
| monthly_cancellations | Monthly cancellation statistics |

## 5. Sales and Exchange Rate Integration

The Silver transaction data is integrated with historical exchange rates.

The integration uses a backward as-of merge.

This means each transaction is matched with the latest available exchange rate on or before its transaction date.

This approach handles weekends and holidays when exchange rates may not be available.

The following revenue columns are calculated:

- `revenue_gbp = quantity × unit_price_gbp`
- `revenue_eur = revenue_gbp × gbp_to_eur`
- `revenue_usd = revenue_gbp × gbp_to_usd`

The integration preserves the original transaction row count.

## 6. Data Grain

The grain of the integrated sales dataset is:

**One row represents one product transaction line within an invoice.**

This means an invoice may contain multiple rows when it includes multiple products.

## 7. Data Quality and Validation

Data quality checks are performed throughout the pipeline.

The validation process checks:

- Original row count reconciliation.
- Negative prices in Silver.
- Duplicate records in Silver.
- Missing required values.
- Missing product descriptions.
- Missing quarantine reasons.
- Integration row count consistency.
- Missing exchange rates.
- Unique monthly records.
- Valid cancellation rates.
- Missing revenue values in Gold datasets.

## 8. Project Results

### 8.1 Data Cleaning Summary

| Metric | Result |
|---|---:|
| Original rows | 1,067,371 |
| Silver rows | 1,055,233 |
| Quarantined rows | 12,138 |
| Cancelled rows in Silver | 19,433 |

### 8.2 Gold Layer Outputs

| Dataset | Number of Rows |
|---|---:|
| Monthly Sales | 25 |
| Top Products | 8,999 |
| Country Sales | 43 |
| Monthly Cancellations | 25 |

### 8.3 Exchange Rate Integration

- Silver transaction records: 1,055,233
- Integrated transaction records: 1,055,233
- Missing EUR/USD exchange rates: 0
- Maximum exchange rate date difference: 2 days

## 9. PostgreSQL Data Warehouse

The project uses PostgreSQL as its data warehouse.

The database follows a Star Schema consisting of one fact table and five dimension tables.

### Fact Table

- `fact_sales`

### Dimension Tables

- `dim_country`
- `dim_customer`
- `dim_product`
- `dim_date`
- `dim_exchange_rate`

An additional `etl_watermarks` table is used to track incremental loading progress.

The fact table contains 1,055,233 records after the initial data load.

## 10. SQL Analytics

SQL analytics queries are stored in `sql/analytics.sql`.

The project includes five analytical queries:

1. Monthly Revenue Analysis
2. Top 10 Products by Revenue
3. Top 10 Countries by Revenue
4. Sales Cancellation Rate
5. Revenue by Currency (GBP, EUR, USD)

All five queries were executed using PostgreSQL.

The query results and visualizations are saved in `sql/results/`.

The results support the analysis of sales performance, product performance, country performance, cancellations, and revenue across currencies.

**Note:** The cancellation rate query calculates the percentage of cancelled transaction-line records out of all transaction-line records, not the percentage of cancelled unique invoices.

## 11. Incremental Loading and Watermark Tracking

The project supports incremental loading from the Gold layer into PostgreSQL using the `src/incremental_load.py` script.

### Implementation

- Uses `(source_sheet, source_row)` as a stable source identifier to prevent duplicate records.
- Tracks the last processed source row for each sheet in the PostgreSQL `etl_watermarks` table.
- Supports backfill checks to identify records that are missing from the fact table.
- Uses database transactions to ensure that loading changes and watermark updates are committed together.
- Preserves existing records and does not truncate database tables.

### Validation and Testing

The incremental loading process was tested successfully.

| Test | Result |
|---|---:|
| Existing records before test | 1,055,233 |
| New records in normal run | 0 |
| New records in incremental test | 1 |
| Records after cleanup | 1,055,233 |
| Remaining test records | 0 |
| Remaining test watermarks | 0 |

A final test against the restored PostgreSQL database confirmed:

| Test | Result |
|---|---:|
| Source records | 1,055,233 |
| Existing records | 1,055,233 |
| Rows after watermark / backfill check | 0 |
| New records | 0 |
| Final fact_sales records | 1,055,233 |

The database was already up to date, and no duplicate records were inserted.

### Watermark Results

The `etl_watermarks` table tracks the following source sheets:

| Source Sheet | Last Source Row |
|---|---:|
| Year 2009-2010 | 525,462 |
| Year 2010-2011 | 541,911 |

### Conclusion

The tests confirmed that incremental loading works correctly, duplicate records are prevented, new records can be inserted, and existing database records are preserved.

## 12. Apache Airflow Orchestration

Apache Airflow is used to orchestrate and automate the end-to-end pipeline.

The project uses an Airflow DAG named:

`ecommerce_data_pipeline`

The DAG contains seven tasks executed in sequence:

1. `ingest_data`
2. `clean_data`
3. `validate_data`
4. `integrate_sales_fx`
5. `build_gold`
6. `validate_gold`
7. `incremental_load`

The DAG ensures that each task runs only after the previous task completes successfully.

### Airflow Validation

The complete DAG was triggered and tested successfully.

All seven task instances completed with a successful status.

The pipeline was also tested with the incremental loading process connected to PostgreSQL.

## 13. Project Structure

```text
ecommerce_data_pipeline/
│
├── airflow_local/
│   ├── dags/
│   │   └── ecommerce_pipeline_dag.py
│   ├── logs/
│   └── docker-compose.yaml
│
├── data/
│   ├── bronze/
│   ├── silver/
│   ├── gold/
│   └── quarantine/
│
├── logs/
├── notebooks/
│
├── sql/
│   ├── analytics.sql
│   └── results/
│
├── src/
│   ├── ingest_data.py
│   ├── clean_data.py
│   ├── validate_data.py
│   ├── integrate_sales_fx.py
│   ├── build_gold.py
│   ├── validate_gold.py
│   ├── incremental_load.py
│   └── other supporting scripts
│
├── tests/
├── .gitignore
├── requirements.txt
└── README.md
```

## 14. Technologies Used

- Python
- Pandas
- PostgreSQL
- SQL
- Apache Airflow
- Docker
- Parquet
- REST API
- Matplotlib

## 15. Conclusion

This project demonstrates an end-to-end Data Engineering workflow, starting from raw data ingestion and ending with an analytical data warehouse.

It combines data cleaning, data quality validation, historical exchange rate integration, dimensional modeling, SQL analytics, incremental loading, and workflow orchestration using Apache Airflow.

The final pipeline was successfully executed, and the incremental loading process was validated against PostgreSQL without duplicating existing records.