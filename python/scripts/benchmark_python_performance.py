"""
benchmark_python_performance.py
=====================================================================
Purpose
-------
Measure real execution time AND memory usage for every meaningful
step in the Python EDA/KPI pipeline (data load, each KPI calculation,
each chart generation) -- the Python-side counterpart to
python/scripts/benchmark_queries.py from Step 6, which did the same
thing for SQL.

Why this matters: docs/python_performance_report.md makes specific
claims about how long each step takes and how much memory it uses.
Those numbers come from actually running this script, not from
guessing -- consistent with this project's evidence-based approach
throughout (see, e.g., docs/data_quality_report.md and
docs/sql_analysis/query_catalog.md for the same principle applied
elsewhere).

Two things are measured per step:
  - Wall-clock time (time.perf_counter) -- how long it actually took
  - Peak memory delta (tracemalloc) -- how much additional memory
    Python allocated during that step, which matters for understanding
    whether a step would scale to a much larger dataset

Usage
-----
    python python/scripts/benchmark_python_performance.py
"""

from __future__ import annotations

import sys
import time
import tracemalloc
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from config.db_config import get_sqlalchemy_engine  # noqa: E402
from python.scripts.calculate_kpis import (  # noqa: E402
    company_snapshot, customer_lifetime_value, estimated_discount_cost,
    load_orders, repeat_customer_rate, yoy_growth,
)
from python.scripts.eda_visualizations import (  # noqa: E402
    chart_category_revenue_by_year, chart_correlation_heatmap,
    chart_customer_revenue_vs_margin, chart_discount_vs_margin,
    chart_quarterly_revenue_trend, load_data,
)
from python.utils.chart_export import apply_matplotlib_style  # noqa: E402


def benchmark_step(name: str, func, *args, **kwargs):
    """Run a function once, measuring wall-clock time and peak memory
    delta via tracemalloc. Returns (result, elapsed_seconds, peak_mb)."""
    tracemalloc.start()
    start = time.perf_counter()
    result = func(*args, **kwargs)
    elapsed = time.perf_counter() - start
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    peak_mb = peak / (1024 * 1024)
    print(f"{name:<45} {elapsed*1000:>9.2f} ms   {peak_mb:>8.2f} MB peak")
    return result, elapsed, peak_mb


def main() -> None:
    apply_matplotlib_style()
    engine = get_sqlalchemy_engine()

    print(f"{'Step':<45} {'Time':>12}   {'Memory':>11}")
    print("-" * 72)

    results = {}

    df, t, m = benchmark_step("Load orders (KPI pipeline, joined)", load_orders, engine)
    results["load_orders"] = (t, m)

    _, t, m = benchmark_step("company_snapshot()", company_snapshot, df)
    results["company_snapshot"] = (t, m)

    _, t, m = benchmark_step("yoy_growth()", yoy_growth, df)
    results["yoy_growth"] = (t, m)

    _, t, m = benchmark_step("customer_lifetime_value() [top 20]", customer_lifetime_value, df)
    results["customer_lifetime_value"] = (t, m)

    _, t, m = benchmark_step("repeat_customer_rate()", repeat_customer_rate, df)
    results["repeat_customer_rate"] = (t, m)

    _, t, m = benchmark_step("estimated_discount_cost()", estimated_discount_cost, df)
    results["estimated_discount_cost"] = (t, m)

    eda_df, t, m = benchmark_step("Load orders (EDA pipeline)", load_data, engine)
    results["load_data_eda"] = (t, m)

    _, t, m = benchmark_step("chart_quarterly_revenue_trend()", chart_quarterly_revenue_trend, eda_df)
    results["chart_quarterly_revenue_trend"] = (t, m)

    _, t, m = benchmark_step("chart_discount_vs_margin()", chart_discount_vs_margin, eda_df)
    results["chart_discount_vs_margin"] = (t, m)

    _, t, m = benchmark_step("chart_customer_revenue_vs_margin() [Plotly]", chart_customer_revenue_vs_margin, eda_df)
    results["chart_customer_revenue_vs_margin"] = (t, m)

    _, t, m = benchmark_step("chart_category_revenue_by_year() [Plotly]", chart_category_revenue_by_year, eda_df)
    results["chart_category_revenue_by_year"] = (t, m)

    _, t, m = benchmark_step("chart_correlation_heatmap()", chart_correlation_heatmap, eda_df)
    results["chart_correlation_heatmap"] = (t, m)

    total_time = sum(v[0] for v in results.values())
    print("-" * 72)
    print(f"{'TOTAL':<45} {total_time*1000:>9.2f} ms")
    print(f"\nSlowest step: {max(results.items(), key=lambda kv: kv[1][0])}")
    print(f"Highest memory step: {max(results.items(), key=lambda kv: kv[1][1])}")

    engine.dispose()


if __name__ == "__main__":
    main()
