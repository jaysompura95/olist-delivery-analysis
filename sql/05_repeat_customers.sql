-- How many customers ever come back?
WITH per_customer AS (
    SELECT customer_unique_id, COUNT(*) AS n
    FROM order_facts
    GROUP BY customer_unique_id
)
SELECT COUNT(*) AS customers,
       SUM(n > 1) AS repeat_customers,
       ROUND(100.0 * AVG(n > 1), 2) AS repeat_pct
FROM per_customer;
