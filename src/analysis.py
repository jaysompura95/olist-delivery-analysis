"""Load the Olist CSVs into SQLite, run the SQL, test the late-delivery effect."""
import sqlite3
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parent.parent
DATA, SQL, OUT = ROOT / "data", ROOT / "sql", ROOT / "output"

TABLES = {
    "orders": "olist_orders_dataset.csv",
    "order_items": "olist_order_items_dataset.csv",
    "reviews": "olist_order_reviews_dataset.csv",
    "customers": "olist_customers_dataset.csv",
    "products": "olist_products_dataset.csv",
    "translation": "product_category_name_translation.csv",
}


def build_db() -> sqlite3.Connection:
    con = sqlite3.connect(DATA / "olist.db")
    for table, file in TABLES.items():
        pd.read_csv(DATA / file, encoding="utf-8-sig").to_sql(table, con, if_exists="replace", index=False)
    con.executescript((SQL / "00_orders_view.sql").read_text())
    return con


def late_effect(df: pd.DataFrame) -> dict:
    """Compare low reviews (1-2 stars) between late and on-time orders."""
    df = df.dropna(subset=["review_score"])
    late = df[df.days_vs_estimate > 0]
    ontime = df[df.days_vs_estimate <= 0]
    p1, p0 = (late.review_score <= 2).mean(), (ontime.review_score <= 2).mean()
    n1, n0 = len(late), len(ontime)
    diff = p1 - p0
    se = np.sqrt(p1 * (1 - p1) / n1 + p0 * (1 - p0) / n0)
    table = pd.crosstab(df.days_vs_estimate > 0, df.review_score <= 2)
    chi2, p_chi, _, _ = stats.chi2_contingency(table)
    u = stats.mannwhitneyu(late.review_score, ontime.review_score)
    return {
        "late_orders": n1, "ontime_orders": n0,
        "low_pct_late": 100 * p1, "low_pct_ontime": 100 * p0,
        "diff_pts": 100 * diff,
        "ci_low": 100 * (diff - 1.96 * se), "ci_high": 100 * (diff + 1.96 * se),
        "risk_ratio": p1 / p0,
        "chi2": chi2, "p_chi2": p_chi, "p_mannwhitney": u.pvalue,
    }


def bar(frame, x, y, title, ylabel, path):
    fig, ax = plt.subplots(figsize=(8, 4.5))
    bars = ax.bar(frame[x], frame[y], color="#333333")
    ax.bar_label(bars, fmt="%.1f%%")
    ax.set_title(title)
    ax.set_ylabel(ylabel)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def main():
    OUT.mkdir(exist_ok=True)
    (OUT / "tableau").mkdir(exist_ok=True)
    con = build_db()

    results = {}
    for file in sorted(SQL.glob("0[1-9]*.sql")):
        results[file.stem] = pd.read_sql(file.read_text(), con)
        results[file.stem].to_csv(OUT / f"{file.stem}.csv", index=False)
        print(f"\n== {file.stem}\n{results[file.stem].to_string(index=False)}")

    facts = pd.read_sql("SELECT * FROM order_facts", con)
    facts.drop(columns=["customer_unique_id"]).to_csv(OUT / "tableau" / "order_facts.csv", index=False)

    effect = late_effect(facts)
    pd.Series(effect).to_csv(OUT / "late_effect_test.csv", header=False)
    print("\n== late effect", {k: round(float(v), 4) for k, v in effect.items()})

    # Does the gap hold inside each big state, or is it just a location effect?
    rows = []
    for state, g in facts.groupby("customer_state"):
        if len(g) >= 2000:
            e = late_effect(g)
            rows.append({"state": state, "low_pct_late": round(e["low_pct_late"], 1),
                         "low_pct_ontime": round(e["low_pct_ontime"], 1),
                         "diff_pts": round(e["diff_pts"], 1)})
    by_state = pd.DataFrame(rows)
    by_state.to_csv(OUT / "late_effect_by_state.csv", index=False)
    print("\n== by state\n", by_state.to_string(index=False))

    print("\norders:", len(facts), "reviewed:", int(facts.review_score.notna().sum()),
          "revenue:", round(facts.revenue.sum(), 2), "late %:", round(100 * (facts.days_vs_estimate > 0).mean(), 2))

    bar(results["02_delay_buckets"], "delay_bucket", "low_review_pct",
        "Share of 1-2 star reviews by delivery delay", "% of reviewed orders", OUT / "low_reviews_by_delay.png")
    bar(results["03_state_performance"], "state", "late_pct",
        "Late delivery rate by state (500+ orders)", "% of delivered orders", OUT / "late_rate_by_state.png")


if __name__ == "__main__":
    main()
