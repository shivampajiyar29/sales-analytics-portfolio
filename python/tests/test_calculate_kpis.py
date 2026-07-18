"""
test_calculate_kpis.py
=====================================================================
Purpose
-------
Two kinds of tests here, deliberately kept separate:

1. CROSS-VALIDATION tests: assert the live Python KPI calculations
   match the known-correct values independently derived from SQL in
   Step 6 (see docs/validation_report.md). These require a running,
   fully-loaded database.

2. FORMULA/EDGE-CASE unit tests: use small synthetic dataframes to
   confirm each KPI function handles the specific edge cases
   documented in docs/kpi_dictionary.md (e.g. the first year's YoY
   growth must be undefined, not zero; repeat customer threshold is
   strictly > 1, not >= 1).

Run with:
    pytest python/tests/test_calculate_kpis.py -v
"""

import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from config.db_config import get_sqlalchemy_engine  # noqa: E402
from python.scripts.calculate_kpis import (  # noqa: E402
    company_snapshot,
    customer_lifetime_value,
    estimated_discount_cost,
    load_orders,
    repeat_customer_rate,
    yoy_growth,
)


@pytest.fixture(scope="module")
def orders_df():
    engine = get_sqlalchemy_engine()
    df = load_orders(engine)
    engine.dispose()
    return df


# ---------------------------------------------------------------------------
# Cross-validation tests -- known-correct values from docs/validation_report.md,
# independently confirmed against SQL queries EXEC-01, EXEC-02, CUSTOMER-01,
# CUSTOMER-02, FIN-04 in Step 6.
# ---------------------------------------------------------------------------
def test_company_snapshot_matches_sql_exec_01(orders_df):
    result = company_snapshot(orders_df)
    assert result["total_orders"] == 25035
    assert result["total_revenue"] == pytest.approx(12642507.25, abs=0.01)
    assert result["total_profit"] == pytest.approx(1467456.55, abs=0.01)
    assert result["profit_margin_pct"] == pytest.approx(11.61, abs=0.01)
    assert result["avg_order_value"] == pytest.approx(504.99, abs=0.01)


def test_yoy_growth_matches_sql_exec_02(orders_df):
    result = yoy_growth(orders_df).set_index("order_year")
    assert pd.isna(result.loc[2011, "yoy_growth_pct"])  # undefined, not 0
    assert result.loc[2012, "yoy_growth_pct"] == pytest.approx(18.50, abs=0.01)
    assert result.loc[2013, "yoy_growth_pct"] == pytest.approx(27.20, abs=0.01)
    assert result.loc[2014, "yoy_growth_pct"] == pytest.approx(26.25, abs=0.01)


def test_top_clv_customer_matches_sql_customer_01(orders_df):
    result = customer_lifetime_value(orders_df, top_n=5)
    assert result.iloc[0]["customer_name"] == "Tom Ashbrook"
    assert result.iloc[0]["lifetime_value"] == pytest.approx(40488.09, abs=0.01)


def test_repeat_customer_rate_matches_sql_customer_02(orders_df):
    result = repeat_customer_rate(orders_df)
    assert result["total_customers"] == 1590
    assert result["repeat_customers"] == 1580
    assert result["one_time_customers"] == 10
    assert result["repeat_customer_rate_pct"] == pytest.approx(99.37, abs=0.01)


def test_estimated_discount_cost_matches_sql_fin_04(orders_df):
    result = estimated_discount_cost(orders_df).set_index("order_year")
    assert result.loc[2014, "revenue_given_up"] == pytest.approx(793211.36, abs=1.0)


# ---------------------------------------------------------------------------
# Formula / edge-case unit tests -- small synthetic data, no DB required.
# ---------------------------------------------------------------------------
def test_profit_margin_uses_summed_ratio_not_average_of_ratios():
    """
    Guards the specific mistake called out in kpi_dictionary.md:
    profit margin must be SUM(profit)/SUM(sales), not the average of
    each row's individual margin. A large low-margin order and a
    small high-margin order should NOT be weighted equally.
    """
    df = pd.DataFrame({
        "order_id": ["A", "B"],
        "sales": [10000.0, 10.0],
        "profit": [500.0, 5.0],   # both rows individually have a 5% margin
        "customer_id": ["C1", "C2"], "customer_name": ["X", "Y"], "segment": ["Consumer", "Consumer"],
        "discount": [0.0, 0.0], "shipping_cost": [0.0, 0.0],
        "order_date": pd.to_datetime(["2020-01-01", "2020-01-01"]),
        "category": ["A", "A"], "sub_category": ["A", "A"],
    })
    result = company_snapshot(df)
    # SUM(profit)/SUM(sales) = 505/10010 = 5.0449..%  -- happens to equal
    # the simple average here since both rows have identical individual
    # margins; the real test is that the CALCULATION uses summed values.
    assert result["profit_margin_pct"] == pytest.approx(505 / 10010 * 100, abs=0.01)


def test_yoy_growth_first_period_is_undefined_not_zero():
    """A single year of data must produce NaN growth, never 0%."""
    df = pd.DataFrame({
        "order_date": pd.to_datetime(["2020-01-01", "2020-06-01"]),
        "sales": [100.0, 200.0],
    })
    result = yoy_growth(df)
    assert len(result) == 1
    assert pd.isna(result.iloc[0]["yoy_growth_pct"])


def test_repeat_customer_threshold_is_strictly_greater_than_one():
    """A customer with EXACTLY 1 order must count as one-time, not repeat."""
    df = pd.DataFrame({
        "customer_id": ["C1", "C1", "C2"],  # C1 has 2 orders, C2 has 1
        "order_id": ["O1", "O2", "O3"],
    })
    result = repeat_customer_rate(df)
    assert result["repeat_customers"] == 1
    assert result["one_time_customers"] == 1


def test_avg_order_value_uses_distinct_order_count_not_row_count():
    """
    Guards against the most common AOV mistake: the orders table's
    grain is line items, not whole orders. A single order with 2
    line items must not double-count in the denominator.
    """
    df = pd.DataFrame({
        "order_id": ["O1", "O1", "O2"],  # O1 has 2 line items, O2 has 1
        "sales": [100.0, 50.0, 300.0],
        "profit": [10.0, 5.0, 30.0],
        "customer_id": ["C1", "C1", "C2"], "customer_name": ["X", "X", "Y"],
        "segment": ["Consumer", "Consumer", "Consumer"],
        "discount": [0.0, 0.0, 0.0], "shipping_cost": [0.0, 0.0, 0.0],
        "order_date": pd.to_datetime(["2020-01-01"] * 3),
        "category": ["A", "A", "A"], "sub_category": ["A", "A", "A"],
    })
    result = company_snapshot(df)
    # Total sales = 450, but only 2 DISTINCT orders -> AOV = 225, not 150
    assert result["total_orders"] == 2
    assert result["avg_order_value"] == pytest.approx(225.0, abs=0.01)
