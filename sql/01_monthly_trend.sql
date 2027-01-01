-- Monthly revenue and month-over-month growth (2017 onwards; 2016 is too sparse).
WITH monthly AS (
    SELECT STRFTIME('%Y-%m', purchase_date) AS month,
           COUNT(*) AS orders, ROUND(SUM(revenue), 2) AS revenue
    FROM order_facts
    WHERE purchase_date >= '2017-01-01'
    GROUP BY month
)
SELECT month, orders, revenue,
       ROUND(100.0 * (revenue - LAG(revenue) OVER (ORDER BY month))
             / LAG(revenue) OVER (ORDER BY month), 1) AS mom_growth_pct
FROM monthly
ORDER BY month;
