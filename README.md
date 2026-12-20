# E-Commerce Data Engineering Pipeline

## Project Overview

This project builds an end-to-end Data Engineering pipeline using the **UCI Online Retail II** dataset and historical currency exchange rates from **Frankfurter API**.

The project processes e-commerce transaction data, performs data cleaning and validation, integrates historical exchange rates, and generates analytical datasets to support business decision-making.

The pipeline follows the **Medallion Architecture**:

- Bronze Layer: Raw data ingestion.
- Silver Layer: Data cleaning and quality checks.
- Gold Layer: Business-level aggregations and analytical datasets.

## Business Questions

The project aims to answer the following questions:

1. What are the monthly sales and revenue trends?
2. Which products generate the highest revenue?
3. Which countries have the highest number of purchases?
4. What is the monthly cancellation rate?

Revenue is calculated in GBP, EUR, and USD.

## Data Sources

### 1. Online Retail II Dataset

- Source: UCI Machine Learning Repository
- Dataset: Online Retail II
- Format: Excel
- Period: December 2009 – December 2011
- Original records: 1,067,371

Dataset link:
https://archive.ics.uci.edu/dataset/502/online+retail+ii

### 2. Historical Exchange Rates

- Source: Frankfurter API
- Base currency: GBP
- Target currencies: EUR and USD
- Period: December 2009 – December 2011

API endpoint:
https://api.frankfurter.dev/v1/2009-12-01..2011-12-09?base=GBP&symbols=EUR,USD

Exchange rates are used as historical reference rates, not necessarily the actual exchange rates applied to individual transactions.

## Architecture

The project follows a Medallion Architecture.

### Bronze Layer – Raw Data Ingestion

The Bronze layer stores the original source data without applying cleaning transformations.

It includes:

- Online Retail II Excel dataset.
- Historical exchange rates JSON file.

The ingestion script downloads the source datasets and stores them locally.

### Silver Layer – Data Cleaning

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

### Quarantine Layer

Invalid records are stored separately instead of being permanently deleted.

Each quarantined record includes the reason or reasons for rejection.

This makes data quality issues traceable.

### Gold Layer – Business Analytics

The Gold layer contains aggregated datasets ready for analysis.

It includes:

| Dataset | Description |
|---|---|
| sales_with_fx | Transaction-level sales integrated with exchange rates |
| monthly_sales | Monthly sales and revenue |
| top_products | Products ranked by revenue |
| country_sales | Sales aggregated by country |
| monthly_cancellations | Monthly cancellation statistics |

## Sales and Exchange Rate Integration

The Silver transaction data is integrated with historical exchange rates.

The integration uses a backward as-of merge.

This means each transaction is matched with the latest available exchange rate on or before its transaction date.

This approach handles weekends and holidays when exchange rates may not be available.

The following revenue columns are calculated:

- revenue_gbp = quantity × unit_price_gbp
- revenue_eur = revenue_gbp × gbp_to_eur
- revenue_usd = revenue_gbp × gbp_to_usd

The integration preserves the original transaction row count.

## Data Grain

The grain of the integrated sales dataset is:

**One row represents one product transaction line within an invoice.**

This means an invoice may contain multiple rows when it includes multiple products.

## Data Quality and Validation

Data quality checks are performed during the pipeline.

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

## Project Results

### Data Cleaning Summary

| Metric | Result |
|---|---:|
| Original rows | 1,067,371 |
| Silver rows | 1,055,233 |
| Quarantined rows | 12,138 |
<<<<<<< HEAD
| Cancelled rows in Silver | 19

## Analytics

SQL analytics queries are stored in `sql/analytics.sql`.

The project includes five analytical queries:

1. Monthly Revenue Analysis
2. Top 10 Products by Revenue
3. Top 10 Countries by Revenue
4. Sales Cancellation Rate
5. Revenue by Currency (GBP, EUR, USD)

All five queries were executed successfully using PostgreSQL.

The query results are saved as CSV files in the `results/` directory.

These results support the analysis of sales performance, product performance, country performance, cancellations, and revenue across currencies. 

## Incremental Loading and Watermark Tracking

The project supports incremental loading from the Gold layer into PostgreSQL using the `src/incremental_load.py` script.

### Implementation
- Uses `(source_sheet, source_row)` as a stable source identifier to prevent duplicate records.
- Tracks the last processed source row for each sheet in the PostgreSQL `etl_watermarks` table.
- Supports backfill checks to identify records that are missing from the fact table.
- Uses database transactions to ensure that loading changes and watermark updates are committed together.
- Preserves existing records and does not truncate database tables.

### Validation and Testing

The incremental loading process was tested successfully:

| Test | Result |
|---|---:|
| Existing records before test | 1,055,233 |
| New records in normal run | 0 |
| New records in incremental test | 1 |
| Records after cleanup | 1,055,233 |
| Remaining test records | 0 |
| Remaining test watermarks | 0 |

### Watermark Results

The `etl_watermarks` table tracks the following source sheets:

| Source Sheet | Last Source Row |
|---|---:|
| Year 2009-2010 | 525,462 |
| Year 2010-2011 | 541,911 |

### Conclusion

The tests confirmed that incremental loading works correctly, duplicate records are prevented, new records can be inserted, and existing database records are preserved. 
=======
| Cancelled rows in Silver | 19
>>>>>>> origin/main
