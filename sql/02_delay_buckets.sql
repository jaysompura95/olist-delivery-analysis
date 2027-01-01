-- How does the review score change as the delay grows?
WITH bucketed AS (
    SELECT review_score,
           CASE WHEN days_vs_estimate <= 0 THEN '1. On time or early'
                WHEN days_vs_estimate <= 3 THEN '2. 1-3 days late'
                WHEN days_vs_estimate <= 7 THEN '3. 4-7 days late'
                ELSE '4. 8+ days late' END AS delay_bucket
    FROM order_facts
    WHERE review_score IS NOT NULL
)
SELECT delay_bucket,
       COUNT(*) AS orders,
       ROUND(AVG(review_score), 2) AS avg_score,
       ROUND(100.0 * AVG(review_score <= 2), 1) AS low_review_pct
FROM bucketed
GROUP BY delay_bucket
ORDER BY delay_bucket;
