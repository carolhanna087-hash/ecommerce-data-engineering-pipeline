# E-Commerce Data Engineering Pipeline

## 1. Project Overview

This project builds a Data Engineering Pipeline using the Online Retail II dataset.

The pipeline processes raw e-commerce transaction data, cleans and validates it, integrates historical exchange rates, and creates analytical Gold tables.

The main goal is to transform raw data into reliable datasets that can support business analysis.

## 2. Business Questions

The project aims to answer the following questions:

- What are the monthly sales and revenues?
- Which products generate the highest revenue?
- Which countries have the highest number of purchases?
- What is the monthly cancellation rate?

## 3. Data Sources

### Online Retail II Dataset

- Source: UCI Machine Learning Repository
- Format: Excel
- Contains e-commerce transactions from 2009 to 2011.
- Total original records: 1,067,371.

### Exchange Rates

- Source: Frankfurter API
- Base currency: GBP
- Target currencies: EUR and USD.
- Historical exchange rates are used to convert sales revenue.

## 4. Pipeline Architecture

The project follows a Medallion Architecture.

### Bronze Layer

Stores the original raw data:

- Online Retail II Excel dataset.
- Historical exchange rates JSON file.

### Silver Layer

Contains cleaned and validated transaction data.

Main cleaning operations:

- Remove exact duplicate records.
- Quarantine records with negative prices.
- Check missing required values.
- Fill missing product descriptions with "Unknown".
- Preserve missing customer IDs.
- Identify cancelled invoices using invoice numbers starting with "C".
- Preserve negative quantities as returns.

### Sales and Exchange Rate Integration

The cleaned sales data is integrated with historical exchange rates.

- GBP is the base currency.
- Revenue is calculated in GBP, EUR, and USD.
- The last available exchange rate on or before the transaction date is used.
- The exchange rate date is preserved for tracking.

### Gold Layer

Contains analytical datasets prepared for reporting and business analysis.

The Gold layer includes:

1. `monthly_sales.parquet`
   - Monthly quantity and revenue in GBP, EUR, and USD.

2. `top_products.parquet`
   - Products ranked by revenue.
   - Non-merchandise codes such as M, DOT, and POST are excluded from this ranking only.

3. `country_sales.parquet`
   - Sales revenue and invoice counts by country.

4. `monthly_cancellations.parquet`
   - Monthly invoice counts and cancellation rates.

5. `sales_with_fx.parquet`
   - Integrated transaction-level sales data with exchange rates.

## 5. Data Quality and Validation

The project includes data profiling and validation steps.

### Silver Validation

The following checks were performed:

- Total row count reconciliation.
- No negative prices in Silver.
- No duplicate transaction records.
- No missing required values.
- No missing descriptions.
- No missing quarantine reasons.

### Gold Validation

The following checks were performed:

- Integrated row count matches Silver.
- No missing exchange rates.
- Unique months in monthly sales.
- No missing countries.
- Service codes excluded from product ranking.
- Cancellation rates between 0 and 100.
- No missing revenue values.

All Silver and Gold validation checks passed.

## 6. Important Data Decisions

- Missing customer IDs are preserved because these records may still contain valid sales.
- Negative quantities are preserved because they can represent product returns.
- Cancelled invoices are identified separately and excluded from regular sales summaries.
- Negative prices and exact duplicate records are quarantined.
- Exchange rates use the previous available date when an exact transaction date is unavailable.
- Revenue represents sales value, not profit, because product cost data is not available.

## 7. Project Structure

```text
ecommerce_data_pipeline/
│
├── data/
│   ├── bronze/
│   ├── silver/
│   ├── gold/
│   └── quarantine/
│
├── src/
│   ├── ingest_data.py
│   ├── inspect_data.py
│   ├── profile_data.py
│   ├── clean_data.py
│   ├── validate_data.py
│   ├── check_fx_coverage.py
│   ├── integrate_sales_fx.py
│   ├── build_gold.py
│   └── validate_gold.py
│
├── logs/
├── notebooks/
├── tests/
└── README.md
```

## 8. Technologies Used

- Python
- Pandas
- Requests
- PyArrow
- JSON
- Parquet
- UCI Online Retail II Dataset
- Frankfurter Exchange Rates API

## 9. How to Run

Run the following commands from the project root directory.

### Step 1: Install dependencies

```bash
pip install pandas openpyxl pyarrow requests
```

### Step 2: Ingest raw data

```bash
python src/ingest_data.py
```

This step downloads the source files into the Bronze layer if they do not already exist.

### Step 3: Inspect the data (Optional)

```bash
python src/inspect_data.py
```

This script provides an initial overview of the source dataset.

### Step 4: Profile the data

```bash
python src/profile_data.py
```

### Step 5: Clean the data

```bash
python src/clean_data.py
```

### Step 6: Validate Silver

```bash
python src/validate_data.py
```

### Step 7: Check exchange rate coverage

```bash
python src/check_fx_coverage.py
```

### Step 8: Integrate sales with exchange rates

```bash
python src/integrate_sales_fx.py
```

### Step 9: Build Gold tables

```bash
python src/build_gold.py
```

### Step 10: Validate Gold

```bash
python src/validate_gold.py
```

## 10. Current Results

- Original