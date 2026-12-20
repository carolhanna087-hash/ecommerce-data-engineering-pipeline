SELECT
    d.year,
    d.month,
    d.month_name,
    SUM(fs.revenue_gbp) AS monthly_revenue_gbp
FROM fact_sales fs
JOIN dim_date d
    ON fs.date_key = d.date_key
WHERE fs.is_cancelled = FALSE
GROUP BY
    d.year,
    d.month,
    d.month_name
ORDER BY
    d.year,
    d.month;