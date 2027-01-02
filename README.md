<div align="center">

# Delivery Delay and Review Analysis

**How much does a late delivery hurt a customer's review?**

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![SQL](https://img.shields.io/badge/SQL-SQLite-003B57?logo=sqlite&logoColor=white)
![pandas](https://img.shields.io/badge/pandas-150458?logo=pandas&logoColor=white)
![JavaScript](https://img.shields.io/badge/Dashboard-JavaScript-F7DF1E?logo=javascript&logoColor=black)

### [Open the live dashboard](https://jaysompura95.github.io/olist-delivery-analysis/dashboard/)

[![Dashboard](dashboard/dashboard.png)](https://jaysompura95.github.io/olist-delivery-analysis/dashboard/)

</div>

## At a glance

| 96,470 | 6.8% | 62.9% vs 9.5% | 24% |
|:---:|:---:|:---:|:---:|
| delivered orders | arrived late | 1-2 star reviews: late vs on time | of late orders are in Rio de Janeiro |

## The question
Olist is a Brazilian e-commerce marketplace. Using its public orders from 2016-2018, this project asks whether late delivery goes with bad reviews, how fast the damage grows, and where to act first.

## Findings

| Delivery | Orders | Avg. score | 1-2 star reviews |
|---|---:|---:|---:|
| On time or early | 89,936 | 4.28 | 9.5% |
| 1-3 days late | 1,870 | 3.28 | 32.4% |
| 4-7 days late | 1,802 | 2.09 | 68.1% |
| 8+ days late | 2,862 | 1.69 | 79.5% |

- The gap between late and on-time orders is **53.3 points** (95% CI 52.1 to 54.5; chi-square p < 0.001).
- It holds inside each of the 8 states with 2,000+ orders (43 to 62 points).
- Rio de Janeiro has 13% of orders but **24% of late orders** (late rate 12.1% vs 4.5% in Sao Paulo).
- Only 3.0% of customers ordered more than once.

## Recommendations
1. **Start with Rio de Janeiro:** high volume and a high late rate.
2. **Warn customers early** when an order will miss its date, and A/B test whether that reduces low reviews.
3. **Watch 1-3 day delays:** low reviews already triple there.

## How it works

```mermaid
flowchart LR
  A[Olist CSV files] --> B[SQLite]
  B --> C[SQL: one row per order]
  C --> D[Analysis queries]
  C --> E[Significance tests]
  C --> F[Interactive dashboard]
```

**SQL used:** CTEs, joins, `ROW_NUMBER`, `LAG`, `RANK`, windowed `SUM`.

## Run it
1. Download the [Olist dataset](https://www.kaggle.com/olistbr/brazilian-ecommerce) and put the CSV files in a folder named `data/`.
2. Install and run:

```bash
pip install -r requirements.txt
python src/analysis.py     # tables, tests, charts
python src/dashboard.py    # rebuild the dashboard
```

## Project structure
```text
sql/        one query per question
src/        analysis and dashboard scripts
output/     result tables and charts
dashboard/  interactive HTML dashboard
```

## Limitations
- This is observational data: a strong association, not proof that lateness alone causes low scores.
- "Late" means the delivery date is after the estimated date.
- Cancelled and lost orders are not included. Revenue excludes freight.
- The data is from 2016-2018. Results come from a copy with 100,000 review rows; other versions may differ slightly.
