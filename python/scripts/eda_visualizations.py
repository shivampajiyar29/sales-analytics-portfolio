"""
eda_visualizations.py
=====================================================================
Purpose
-------
Exploratory Data Analysis: generate the charts that support this
project's key findings, following docs/visualization_guidelines.md
(chart type selection, color palette, titles that state the finding).

Every chart is automatically exported via python/utils/chart_export.py
to data/exports/charts/ -- nothing here is "just shown in a notebook
and lost." Each chart is also explicitly linked to a page in
docs/powerbi/dashboard_mapping.md, so this script doubles as the
prototyping step for what Power BI will later reproduce as native
visuals.

Usage
-----
    python python/scripts/eda_visualizations.py
"""

from __future__ import annotations

import logging
import sys
import time
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import plotly.express as px

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))
from config.db_config import get_sqlalchemy_engine, DB_SCHEMA  # noqa: E402
from python.utils.chart_export import (  # noqa: E402
    PALETTE, apply_matplotlib_style, save_matplotlib_chart, save_plotly_chart,
)

LOG_PATH = PROJECT_ROOT / "logs" / "eda_visualizations.log"
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[logging.StreamHandler(sys.stdout), logging.FileHandler(LOG_PATH, mode="w")],
)
logger = logging.getLogger(__name__)


def load_data(engine) -> pd.DataFrame:
    query = f"""
        SELECT o.order_date, o.sales, o.profit, o.discount,
               c.customer_name, c.segment,
               p.category, p.sub_category
        FROM {DB_SCHEMA}.orders o
        JOIN {DB_SCHEMA}.customers c ON o.customer_id = c.customer_id
        JOIN {DB_SCHEMA}.products p ON o.product_key = p.product_key
    """
    df = pd.read_sql(query, engine, parse_dates=["order_date"])
    logger.info(f"Loaded {len(df):,} rows for EDA")
    return df


# ---------------------------------------------------------------------------
# Chart 1: Quarterly revenue trend (maps to Page 1: Executive Summary /
# Page 6: Forecasting -- EXEC-04 in dashboard_mapping.md)
# Chart type: line chart -- per visualization_guidelines.md, trend-over-time
# data uses a line chart, not bars.
# ---------------------------------------------------------------------------
def chart_quarterly_revenue_trend(df: pd.DataFrame):
    quarterly = (
        df.set_index("order_date")["sales"]
        .resample("QE").sum()
        .reset_index()
    )
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(quarterly["order_date"], quarterly["sales"],
            marker="o", color=PALETTE["primary"], linewidth=2)
    ax.set_title("Q4 Is Consistently GlobalMart's Strongest Quarter, Every Year")
    ax.set_xlabel("Quarter")
    ax.set_ylabel("Revenue ($)")
    ax.yaxis.set_major_formatter(lambda x, _: f"${x/1e6:.1f}M" if x >= 1e6 else f"${x/1e3:.0f}K")
    save_matplotlib_chart(fig, "executive_quarterly_revenue_trend")
    plt.close(fig)


# ---------------------------------------------------------------------------
# Chart 2: Discount bracket vs. profit margin (maps to Page 2: Sales
# Analysis -- SALES-02)
# Chart type: bar chart with color-coded positive/negative bars -- per
# guidelines, red/green reserved for performance signaling.
# ---------------------------------------------------------------------------
def chart_discount_vs_margin(df: pd.DataFrame):
    bins = [-0.001, 0, 0.10, 0.20, 0.30, 1.0]
    labels = ["No Discount", "1-10%", "11-20%", "21-30%", "30%+"]
    df = df.copy()
    df["discount_bracket"] = pd.cut(df["discount"], bins=bins, labels=labels)
    summary = df.groupby("discount_bracket", observed=True).agg(
        revenue=("sales", "sum"), profit=("profit", "sum")
    ).reset_index()
    summary["margin_pct"] = (summary["profit"] / summary["revenue"] * 100).round(2)

    colors = [PALETTE["positive"] if m >= 0 else PALETTE["negative"] for m in summary["margin_pct"]]
    fig, ax = plt.subplots(figsize=(9, 5))
    bars = ax.bar(summary["discount_bracket"], summary["margin_pct"], color=colors)
    ax.axhline(0, color="black", linewidth=0.8)  # secondary cue beyond color, per accessibility guideline
    ax.set_title("Discounts Above 20% Turn Profitable Orders Into Losses")
    ax.set_ylabel("Profit Margin (%)")
    ax.set_xlabel("Discount Bracket")
    for bar, val in zip(bars, summary["margin_pct"]):
        ax.annotate(f"{val:+.1f}%", (bar.get_x() + bar.get_width() / 2, val),
                    ha="center", va="bottom" if val >= 0 else "top", fontsize=9)
    save_matplotlib_chart(fig, "sales_discount_bracket_vs_margin")
    plt.close(fig)


# ---------------------------------------------------------------------------
# Chart 3: Customer revenue vs. margin scatter (maps to Page 5: Customer
# Analysis -- CUSTOMER-05)
# Chart type: scatter plot -- per guidelines, this is the ONLY chart type
# that shows the "high revenue, negative margin" quadrant pattern directly.
# Uses Plotly (not matplotlib) specifically for its interactive hover
# tooltips, which matter here since the whole point is identifying WHICH
# customers fall in the risky quadrant.
# ---------------------------------------------------------------------------
def chart_customer_revenue_vs_margin(df: pd.DataFrame):
    customer_summary = df.groupby("customer_name").agg(
        revenue=("sales", "sum"), profit=("profit", "sum")
    ).reset_index()
    customer_summary["margin_pct"] = (customer_summary["profit"] / customer_summary["revenue"] * 100).round(2)
    avg_revenue = customer_summary["revenue"].mean()

    fig = px.scatter(
        customer_summary, x="revenue", y="margin_pct", hover_name="customer_name",
        title="Some High-Revenue Customers Are Actually Unprofitable",
        labels={"revenue": "Lifetime Revenue ($)", "margin_pct": "Profit Margin (%)"},
        color=customer_summary["margin_pct"] < 0,
        color_discrete_map={True: PALETTE["negative"], False: PALETTE["primary"]},
    )
    fig.add_hline(y=0, line_dash="dash", line_color="black")  # zero-margin reference line
    fig.add_vline(x=avg_revenue, line_dash="dot", line_color="gray")  # avg-revenue reference line
    fig.update_layout(showlegend=False)
    save_plotly_chart(fig, "customer_revenue_vs_margin_scatter")


# ---------------------------------------------------------------------------
# Chart 4: Revenue by category over time (maps to Page 4: Product Analysis
# -- EXEC-03)
# Chart type: stacked/grouped bar chart -- category comparison over time.
# ---------------------------------------------------------------------------
def chart_category_revenue_by_year(df: pd.DataFrame):
    df = df.copy()
    df["order_year"] = df["order_date"].dt.year
    summary = df.groupby(["order_year", "category"])["sales"].sum().reset_index()

    category_colors = {
        "Technology": PALETTE["category_technology"],
        "Furniture": PALETTE["category_furniture"],
        "Office Supplies": PALETTE["category_office_supplies"],
    }
    fig = px.bar(
        summary, x="order_year", y="sales", color="category", barmode="group",
        title="Technology Consistently Leads Category Revenue Every Year",
        labels={"order_year": "Year", "sales": "Revenue ($)", "category": "Category"},
        color_discrete_map=category_colors,
    )
    save_plotly_chart(fig, "product_category_revenue_by_year")


# ---------------------------------------------------------------------------
# Chart 5: Correlation heatmap of numeric fields (general EDA -- supports
# Page 4/Page 2 analysis; not mapped to one specific dashboard visual, since
# a correlation heatmap is an analyst diagnostic tool, not a stakeholder-
# facing chart)
# ---------------------------------------------------------------------------
def chart_correlation_heatmap(df: pd.DataFrame):
    numeric_cols = ["sales", "profit", "discount"]
    corr = df[numeric_cols].corr().round(2)

    fig, ax = plt.subplots(figsize=(5, 4))
    im = ax.imshow(corr, cmap="RdBu_r", vmin=-1, vmax=1)
    ax.set_xticks(range(len(numeric_cols)))
    ax.set_yticks(range(len(numeric_cols)))
    ax.set_xticklabels(numeric_cols)
    ax.set_yticklabels(numeric_cols)
    for i in range(len(numeric_cols)):
        for j in range(len(numeric_cols)):
            ax.text(j, i, corr.iloc[i, j], ha="center", va="center")
    ax.set_title("Correlation: Sales, Profit, Discount")
    fig.colorbar(im, ax=ax, shrink=0.8)
    save_matplotlib_chart(fig, "eda_correlation_heatmap")
    plt.close(fig)
    return corr


def main() -> None:
    start = time.perf_counter()
    apply_matplotlib_style()

    engine = get_sqlalchemy_engine()
    df = load_data(engine)

    logger.info("Generating charts...")
    chart_quarterly_revenue_trend(df)
    chart_discount_vs_margin(df)
    chart_customer_revenue_vs_margin(df)
    chart_category_revenue_by_year(df)
    corr = chart_correlation_heatmap(df)

    logger.info(f"Sales-Discount correlation: {corr.loc['sales', 'discount']}")
    logger.info(f"Profit-Discount correlation: {corr.loc['profit', 'discount']}")

    elapsed = time.perf_counter() - start
    logger.info(f"EDA visualization generation completed in {elapsed:.2f}s")


if __name__ == "__main__":
    main()
