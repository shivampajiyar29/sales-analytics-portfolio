"""
calculate_kpis.py
=====================================================================
Purpose
-------
Compute every KPI defined in docs/kpi_dictionary.md, independently in
Python/Pandas -- reading from the same PostgreSQL database the SQL
queries (Step 6) use, but WITHOUT copy-pasting SQL results. This
independence is deliberate: if the Python and SQL numbers agree (see
docs/validation_report.md), that's real evidence both the formulas
and the underlying data pipeline are correct, not just that one
script trusts the other.

Every function here implements the EXACT formula documented in
docs/kpi_dictionary.md -- read that document first if a formula here
looks surprising; the reasoning lives there, not repeated per-function.

Usage
-----
    python python/scripts/calculate_kpis.py
"""

from __future__ import annotations

import logging
import sys
import time
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))
from config.db_config import get_sqlalchemy_engine, DB_SCHEMA  # noqa: E402

LOG_PATH = PROJECT_ROOT / "logs" / "calculate_kpis.log"
EXPORT_PATH = PROJECT_ROOT / "data" / "exports" / "kpi_summary.xlsx"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[logging.StreamHandler(sys.stdout), logging.FileHandler(LOG_PATH, mode="w")],
)
logger = logging.getLogger(__name__)


def load_orders(engine) -> pd.DataFrame:
    """
    Load the full orders fact table, joined to its dimensions, into a
    single Pandas dataframe. Loading the join once here (rather than
    per-KPI-function) keeps every KPI function focused purely on
    calculation logic, not data access.
    """
    query = f"""
        SELECT
            o.order_line_id, o.order_id, o.order_date, o.customer_id,
            o.sales, o.profit, o.discount, o.shipping_cost,
            c.customer_name, c.segment,
            p.category, p.sub_category
        FROM {DB_SCHEMA}.orders o
        JOIN {DB_SCHEMA}.customers c ON o.customer_id = c.customer_id
        JOIN {DB_SCHEMA}.products p ON o.product_key = p.product_key
    """
    df = pd.read_sql(query, engine, parse_dates=["order_date"])
    logger.info(f"Loaded {len(df):,} order rows from PostgreSQL for KPI calculation")
    return df


# ---------------------------------------------------------------------------
# KPI 1: Company-wide snapshot (Revenue, Profit, Margin, AOV)
# Cross-validates against SQL query EXEC-01.
# ---------------------------------------------------------------------------
def company_snapshot(df: pd.DataFrame) -> dict:
    total_orders = df["order_id"].nunique()  # matches SQL's COUNT(DISTINCT order_id)
    total_revenue = df["sales"].sum()
    total_profit = df["profit"].sum()
    profit_margin_pct = (total_profit / total_revenue * 100) if total_revenue else None
    avg_order_value = (total_revenue / total_orders) if total_orders else None

    return {
        "total_orders": total_orders,
        "total_revenue": round(total_revenue, 2),
        "total_profit": round(total_profit, 2),
        "profit_margin_pct": round(profit_margin_pct, 2),
        "avg_order_value": round(avg_order_value, 2),
    }


# ---------------------------------------------------------------------------
# KPI 2: Year-over-Year revenue growth
# Cross-validates against SQL query EXEC-02.
# ---------------------------------------------------------------------------
def yoy_growth(df: pd.DataFrame) -> pd.DataFrame:
    yearly = (
        df.assign(order_year=df["order_date"].dt.year)
        .groupby("order_year")["sales"].sum()
        .reset_index(name="revenue")
        .sort_values("order_year")
    )
    # .shift(1) is Pandas' equivalent of SQL's LAG() -- both look at
    # the previous row in a defined order. The first year correctly
    # gets NaN (undefined growth), matching the SQL version's NULL,
    # per the documented edge case in kpi_dictionary.md.
    yearly["prior_year_revenue"] = yearly["revenue"].shift(1)
    yearly["yoy_growth_pct"] = (
        (yearly["revenue"] - yearly["prior_year_revenue"]) / yearly["prior_year_revenue"] * 100
    ).round(2)
    yearly["revenue"] = yearly["revenue"].round(2)
    return yearly


# ---------------------------------------------------------------------------
# KPI 3: Customer Lifetime Value (top 20)
# Cross-validates against SQL query CUSTOMER-01.
# ---------------------------------------------------------------------------
def customer_lifetime_value(df: pd.DataFrame, top_n: int = 20) -> pd.DataFrame:
    clv = (
        df.groupby(["customer_name", "segment"])
        .agg(total_orders=("order_id", "nunique"), lifetime_value=("sales", "sum"))
        .reset_index()
    )
    clv["avg_order_value"] = (clv["lifetime_value"] / clv["total_orders"]).round(2)
    clv["lifetime_value"] = clv["lifetime_value"].round(2)
    return clv.sort_values("lifetime_value", ascending=False).head(top_n).reset_index(drop=True)


# ---------------------------------------------------------------------------
# KPI 4: Repeat Customer Rate
# Cross-validates against SQL query CUSTOMER-02.
# ---------------------------------------------------------------------------
def repeat_customer_rate(df: pd.DataFrame) -> dict:
    orders_per_customer = df.groupby("customer_id")["order_id"].nunique()
    total_customers = len(orders_per_customer)
    repeat_customers = (orders_per_customer > 1).sum()  # strictly > 1, per kpi_dictionary.md
    one_time_customers = total_customers - repeat_customers

    return {
        "total_customers": int(total_customers),
        "repeat_customers": int(repeat_customers),
        "one_time_customers": int(one_time_customers),
        "repeat_customer_rate_pct": round(repeat_customers / total_customers * 100, 2),
    }


# ---------------------------------------------------------------------------
# KPI 5: Estimated cost of discounting, by year
# Cross-validates against SQL query FIN-04.
# ---------------------------------------------------------------------------
def estimated_discount_cost(df: pd.DataFrame) -> pd.DataFrame:
    discounted = df[df["discount"] > 0].copy()
    discounted["revenue_given_up"] = (
        discounted["sales"] / (1 - discounted["discount"]) - discounted["sales"]
    )
    result = (
        df.assign(order_year=df["order_date"].dt.year)
        .groupby("order_year")["sales"].sum()
        .reset_index(name="actual_revenue")
    )
    given_up_by_year = (
        discounted.assign(order_year=discounted["order_date"].dt.year)
        .groupby("order_year")["revenue_given_up"].sum()
        .reset_index()
    )
    result = result.merge(given_up_by_year, on="order_year", how="left")
    result["actual_revenue"] = result["actual_revenue"].round(2)
    result["revenue_given_up"] = result["revenue_given_up"].round(2)
    return result


def export_to_excel(results: dict[str, pd.DataFrame | dict], path: Path) -> None:
    """
    Export all KPI results to a single multi-sheet Excel workbook via
    openpyxl -- fulfilling the project's stated Excel/OpenPyXL tech
    stack requirement, and giving a non-technical stakeholder a
    reviewable artifact that doesn't require a database connection or
    Python to open.
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    with pd.ExcelWriter(path, engine="openpyxl") as writer:
        for sheet_name, data in results.items():
            if isinstance(data, dict):
                data = pd.DataFrame([data])
            data.to_excel(writer, sheet_name=sheet_name[:31], index=False)  # Excel sheet name limit
    logger.info(f"Exported KPI summary workbook to {path.relative_to(PROJECT_ROOT)}")


def main() -> dict:
    start = time.perf_counter()
    engine = get_sqlalchemy_engine()
    df = load_orders(engine)

    logger.info("Calculating KPIs...")
    results = {
        "company_snapshot": company_snapshot(df),
        "yoy_growth": yoy_growth(df),
        "top_20_clv": customer_lifetime_value(df),
        "repeat_customer_rate": repeat_customer_rate(df),
        "estimated_discount_cost": estimated_discount_cost(df),
    }

    for name, value in results.items():
        logger.info(f"  {name}: computed ({'dict' if isinstance(value, dict) else f'{len(value)} rows'})")

    export_to_excel(results, EXPORT_PATH)

    elapsed = time.perf_counter() - start
    logger.info(f"KPI calculation completed in {elapsed:.2f}s")
    return results


if __name__ == "__main__":
    main()
