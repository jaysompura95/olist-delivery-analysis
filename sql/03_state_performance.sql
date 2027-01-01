-- Which states have the worst late-delivery rate? (states with 500+ orders)
WITH s AS (
    SELECT customer_state AS state,
           COUNT(*) AS orders,
           SUM(days_vs_estimate > 0) AS late_orders,
           ROUND(100.0 * AVG(days_vs_estimate > 0), 1) AS late_pct
    FROM order_facts
    GROUP BY customer_state
    HAVING COUNT(*) >= 500
)
SELECT RANK() OVER (ORDER BY late_pct DESC) AS late_rank,
       state, orders, late_orders, late_pct,
       ROUND(100.0 * late_orders / SUM(late_orders) OVER (), 1) AS share_of_late_pct
FROM s
ORDER BY late_rank;
