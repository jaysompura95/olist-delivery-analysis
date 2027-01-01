-- Top 10 categories by revenue, with cumulative share of all delivered revenue.
WITH cat AS (
    SELECT COALESCE(t.product_category_name_english, 'unknown') AS category,
           SUM(oi.price) AS revenue
    FROM order_items oi
    JOIN order_facts f ON f.order_id = oi.order_id
    LEFT JOIN products p ON p.product_id = oi.product_id
    LEFT JOIN translation t ON t.product_category_name = p.product_category_name
    GROUP BY category
)
SELECT category, ROUND(revenue, 2) AS revenue,
       ROUND(100.0 * SUM(revenue) OVER (ORDER BY revenue DESC, category) / SUM(revenue) OVER (), 1)
           AS cumulative_share_pct
FROM cat
ORDER BY revenue DESC
LIMIT 10;
