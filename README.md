# Do late deliveries hurt customer reviews?

SQL + Python analysis of delivered orders from Olist, a Brazilian e-commerce marketplace (2016-2018).

## Dashboard
[Open the interactive dashboard](https://jaysompura95.github.io/olist-delivery-analysis/dashboard/)

![Dashboard](dashboard/dashboard.png)

## Findings
| Delivery | Orders | Avg. score | 1-2 star reviews |
|---|---|---|---|
| On time or early | 89,936 | 4.28 | 9.5% |
| 1-3 days late | 1,870 | 3.28 | 32.4% |
| 4-7 days late | 1,802 | 2.09 | 68.1% |
| 8+ days late | 2,862 | 1.69 | 79.5% |

- Late orders got 1-2 stars **62.9%** of the time vs **9.5%** on time: a gap of 53.3 points (95% CI 52.1 to 54.5; chi-square p < 0.001).
- The gap holds inside each of the 8 states with 2,000+ orders (43 to 62 points).
- Rio de Janeiro (RJ) has 13% of orders but **24% of late orders** (late rate 12.1% vs 4.5% in Sao Paulo).
- Only 3.0% of customers ordered more than once.

![Low reviews by delay](output/low_reviews_by_delay.png)
![Late rate by state](output/late_rate_by_state.png)

## Recommendations
1. Investigate RJ delivery first: high volume and a high late rate.
2. Message customers before an order passes its estimated date, and A/B test whether this reduces low reviews.
3. Track 1-3 day delays separately: low reviews already triple there.

## Limitations
- Observational data: this shows a strong association, not proof that lateness alone causes low scores (seller, product and distance may also matter).
- "Late" compares calendar dates of actual and estimated delivery.
- Only delivered orders are included, so cancelled or lost orders are missing.
- The data is from 2016-2018. Revenue is item price without freight.

## Run it
1. Download the [Olist dataset](https://www.kaggle.com/olistbr/brazilian-ecommerce) and put the CSV files in `data/`. The data is not included in this repo.
2. `pip install -r requirements.txt`
3. `python src/analysis.py`
4. `python src/dashboard.py` to rebuild the dashboard

## Structure
- `sql/` one query per question (CTEs, window functions: `ROW_NUMBER`, `LAG`, `RANK`, running `SUM`)
- `src/analysis.py` loads SQLite, runs the queries, runs the tests, draws charts
- `output/` result tables and charts

Results above were produced from a GitHub copy of the dataset with 100,000 review rows. Other versions may give slightly different review numbers.
