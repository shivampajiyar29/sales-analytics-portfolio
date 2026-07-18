# Python Performance Report

Measured (not estimated) execution time and peak memory usage for
every step in the Python KPI/EDA pipeline, via
[`python/scripts/benchmark_python_performance.py`](../python/scripts/benchmark_python_performance.py)
— the Python-side counterpart to
[`query_catalog.md`](sql_analysis/query_catalog.md)'s SQL benchmarks.

## Full Results

| Step | Time | Peak Memory |
|---|---|---|
| Load orders (KPI pipeline, joined) | 3,228.44 ms | 57.84 MB |
| `company_snapshot()` | 22.27 ms | 2.66 MB |
| `yoy_growth()` | 13.13 ms | 2.12 MB |
| `customer_lifetime_value()` [top 20] | 74.00 ms | 4.29 MB |
| `repeat_customer_rate()` | 38.72 ms | 3.50 MB |
| `estimated_discount_cost()` | 49.16 ms | 4.51 MB |
| Load orders (EDA pipeline) | 2,026.04 ms | 41.92 MB |
| `chart_quarterly_revenue_trend()` | 715.90 ms | 2.81 MB |
| `chart_discount_vs_margin()` | 524.67 ms | 4.39 MB |
| `chart_customer_revenue_vs_margin()` [Plotly] | 1,507.38 ms | 52.48 MB |
| `chart_category_revenue_by_year()` [Plotly] | 431.34 ms | 33.76 MB |
| `chart_correlation_heatmap()` | 655.80 ms | 9.40 MB |
| **TOTAL** | **9,286.84 ms** | — |

## The Headline Finding: I/O Dominates, Not Computation

**Loading data from PostgreSQL (via `pandas.read_sql`) accounts for
~5.25 seconds of the ~9.29-second total runtime — roughly 56% of all
time spent, across just two load calls.** By contrast, every actual
KPI calculation completes in under 75 milliseconds. This is a
consistent, well-known pattern in data engineering work: **the
network/database round-trip, not in-memory computation, is almost
always the real bottleneck** at this data scale — a lesson that's
easy to state abstractly but more convincing demonstrated with real
numbers from this specific project.

**Practical implication (documented, not acted on, since it's not a
correctness problem at this scale):** if this pipeline needed to run
far more frequently (e.g. as a live refresh every few minutes rather
than an on-demand script), the highest-leverage optimization would be
**loading the joined dataset once and reusing it across all KPI/EDA
functions** — which the existing scripts already do within a single
run (both `calculate_kpis.py` and `eda_visualizations.py` load once,
then pass the dataframe to every function) — rather than optimizing
any individual KPI formula, since none of them are meaningfully slow.

## Plotly Charts Are Notably Heavier Than Matplotlib

Plotly-based charts (`chart_customer_revenue_vs_margin`,
`chart_category_revenue_by_year`) show both higher execution time and
substantially higher peak memory (33–52MB) than their matplotlib
counterparts (2.8–9.4MB) — roughly **10x the memory footprint**. This
is an expected, known tradeoff: Plotly builds a full interactive
JSON/JS representation of the chart (enabling hover tooltips, zoom,
and the HTML export this project relies on), while matplotlib
renders directly to a static image buffer. This project deliberately
uses Plotly specifically where interactivity earns its cost (the
customer scatter plot, where identifying *which* customer a dot
represents matters — see `docs/visualization_guidelines.md`) and
matplotlib everywhere else, rather than defaulting to one library
project-wide.

## Memory Usage Is Comfortably Small at This Data Scale

The single highest peak memory figure in the entire pipeline (57.84MB
for the initial joined data load) is trivial for any modern machine —
this dataset (51,290 orders) is small enough that memory pressure was
never a design concern. This is noted explicitly so the numbers above
are read in proper context: they demonstrate *measurement discipline*
(knowing your pipeline's actual resource profile), not a
performance problem requiring optimization.

## How to Reproduce

```bash
python python/scripts/benchmark_python_performance.py
```

Requires the PostgreSQL database to be running and loaded (Steps 4–5).
