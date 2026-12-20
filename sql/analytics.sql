-- 1. Monthly Revenue
SELECT
    d.year,
    d.month,
    d.month_name,
    SUM(f.revenue_gbp) AS total_revenue_gbp
FROM fact_sales f
JOIN dim_date d
    ON f.date_key = d.date_key
WHERE f.is_cancelled = FALSE
GROUP BY
    d.year,
    d.month,
    d.month_name
ORDER BY
    d.year,
    d.month;
    -- 2. Top 10 Products
SELECT
    p.stock_code,
    p.description,
    SUM(f.quantity) AS total_quantity,
    SUM(f.revenue_gbp) AS total_revenue_gbp
FROM fact_sales f
JOIN dim_product p
    ON f.product_key = p.product_key
WHERE f.is_cancelled = FALSE
GROUP BY
    p.stock_code,
    p.description
ORDER BY total_revenue_gbp DESC
LIMIT 10;
-- 3. Top 10 Countries
SELECT
    c.country_name,
    SUM(f.revenue_gbp) AS total_revenue_gbp
FROM fact_sales f
JOIN dim_country c
    ON f.country_key = c.country_key
WHERE f.is_cancelled = FALSE
GROUP BY c.country_name
ORDER BY total_revenue_gbp DESC
LIMIT 10;
-- 4. Cancellation Rate
SELECT
    COUNT(*) AS total_records,
    COUNT(*) FILTER (WHERE is_cancelled = TRUE) AS cancelled_records,
    COUNT(*) FILTER (WHERE is_cancelled = FALSE) AS completed_records,
    ROUND(
        100.0 * COUNT(*) FILTER (WHERE is_cancelled = TRUE)
        / NULLIF(COUNT(*), 0),
        2
    ) AS cancellation_rate_percentage
FROM fact_sales;
-- 5. Revenue by Currency
SELECT
    SUM(revenue_gbp) AS total_revenue_gbp,
    SUM(revenue_eur) AS total_revenue_eur,
    SUM(revenue_usd) AS total_revenue_usd
FROM fact_sales
WHERE is_cancelled = FALSE; 