-- One row per delivered order. Items and reviews are reduced to one row per order
-- BEFORE joining, so revenue is not double counted.
DROP TABLE IF EXISTS order_facts;
CREATE TABLE order_facts AS
WITH items AS (
    SELECT order_id, SUM(price) AS revenue, SUM(freight_value) AS freight, COUNT(*) AS n_items
    FROM order_items
    GROUP BY order_id
),
latest_review AS (
    SELECT order_id, review_score,
           ROW_NUMBER() OVER (PARTITION BY order_id
                              ORDER BY review_answer_timestamp DESC, review_id) AS rn
    FROM reviews
)
SELECT o.order_id,
       c.customer_unique_id,
       c.customer_state,
       DATE(o.order_purchase_timestamp) AS purchase_date,
       i.revenue, i.freight, i.n_items,
       r.review_score,
       CAST(JULIANDAY(DATE(o.order_delivered_customer_date))
          - JULIANDAY(DATE(o.order_estimated_delivery_date)) AS INTEGER) AS days_vs_estimate
FROM orders o
JOIN customers c ON c.customer_id = o.customer_id
JOIN items i     ON i.order_id = o.order_id
LEFT JOIN latest_review r ON r.order_id = o.order_id AND r.rn = 1
WHERE o.order_status = 'delivered'
  AND o.order_delivered_customer_date IS NOT NULL
  AND o.order_delivered_customer_date <> '';
