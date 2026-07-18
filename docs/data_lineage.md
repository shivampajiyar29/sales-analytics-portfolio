# Data Lineage

Traces where every business-critical field comes from and everywhere
it's used, end to end: raw CSV → cleaning → PostgreSQL → SQL queries
→ Python KPIs → planned Power BI visuals. This is the single document
to check when asking "if this number is wrong, where could the bug
be?" — because it names every stage a value passes through.

## Pipeline Stages (recap)

```mermaid
flowchart LR
    A[Raw CSV<br/>51,290 rows] --> B[clean_data.py]
    B --> C[orders_cleaned.csv]
    C --> D[load_to_postgres.py]
    D --> E[(PostgreSQL<br/>globalmart schema)]
    E --> F[SQL Queries<br/>Step 6]
    E --> G[calculate_kpis.py<br/>Step 7]
    F -.cross-validated against.-> G
    E --> H[Power BI<br/>Import mode<br/>Step 8]
    G -.will cross-validate.-> H
```

## Field-Level Lineage: `sales`

| Stage | Location | Transformation applied |
|---|---|---|
| Raw | `data/raw/global_superstore_orders_raw.csv`, column `Sales` | None — loaded as-is |
| Cleaned | `clean_data.py` → `orders_cleaned.csv`, column `sales` | Column renamed to snake_case only; validated by Pandera schema (`Check.greater_than(0)`) |
| Database | `globalmart.orders.sales` (`NUMERIC(12,2)`) | Loaded via `COPY` in `load_to_postgres.py`; `CHECK (sales > 0)` enforced at the database level |
| SQL | Used in `EXEC-01`, `EXEC-02`, `EXEC-03`, and 20+ other queries | Always aggregated with `SUM()`, never averaged directly |
| Python | `calculate_kpis.py::company_snapshot()`, `yoy_growth()`, etc. | Loaded via `pandas.read_sql`, aggregated with `.sum()` |
| Power BI (planned) | DAX measure `Total Revenue = SUM(orders[sales])` | Must reproduce $12,642,507.25 (validated company-wide total, see `validation_report.md`) |

## Field-Level Lineage: `profit`

| Stage | Location | Transformation applied |
|---|---|---|
| Raw | Column `Profit` | None |
| Cleaned | Column `profit` | Renamed only. **Explicitly allowed to be negative** — no validation check restricts sign, since loss-making line items are real (see `data_quality_report.md`) |
| Database | `globalmart.orders.profit` (`NUMERIC(12,2)`, nullable = false, no sign constraint) | — |
| SQL | `EXEC-01`, `SALES-01` (`HAVING SUM(profit) < 0`), etc. | — |
| Python | `company_snapshot()`, cross-validated to $1,467,456.55 total | — |
| Power BI (planned) | `Total Profit = SUM(orders[profit])`; `Profit Margin % = DIVIDE([Total Profit], [Total Revenue])` | Must reproduce 11.61% company-wide margin |

## Field-Level Lineage: `order_date` (a field with a real bug in its history)

| Stage | Location | Transformation applied |
|---|---|---|
| Raw | Column `Order Date`, string format `DD-MM-YYYY` (e.g. `31-07-2012`) | None |
| Cleaned | **A real bug occurred here first**: initial profiling assumed `MM/DD/YYYY` and silently produced 100% unparseable dates (`docs/data_quality_report.md`, Finding 2). Fixed by parsing with `format='%d-%m-%Y'` in `clean_data.py`, locked in by a regression test | Converted to a real `datetime` type |
| Database | `globalmart.orders.order_date` (`DATE`, `CHECK (ship_date >= order_date)`) | — |
| SQL | `EXEC-02` (`EXTRACT(YEAR FROM order_date)`), `EXEC-04` (`DATE_TRUNC('quarter', ...)`), etc. | — |
| Python | `yoy_growth()` (`.dt.year`), `chart_quarterly_revenue_trend()` (`.resample('QE')`) | — |
| Power BI (planned) | A dedicated **Date dimension table** (to be built in Step 8) marked as a Power BI date table, feeding all time-intelligence DAX functions (`DATESYTD`, `SAMEPERIODLASTYEAR`) | **Critical lineage note:** if the Date table isn't built with the correct format assumption double-checked, the same class of bug that occurred in Step 3 could resurface in Power BI — this is called out explicitly as a build risk in `dashboard_requirements.md` |

## Field-Level Lineage: `product_name` (a field with a different real bug in its history)

| Stage | Location | Transformation applied |
|---|---|---|
| Raw | Column `Product Name`, includes values with embedded literal double-quotes (e.g. `24" Color`) | None |
| Cleaned | Whitespace-stripped only | — |
| Database | **A real bug occurred here**: initial `COPY` used `FORMAT text`, which doesn't understand CSV-style quote-escaping, corrupting 148 product names on first load attempt (`etl_documentation.md`). Fixed by switching to `FORMAT csv` | `globalmart.products.product_name` |
| SQL | Joined via `products.product_key` (a surrogate key — `product_id` alone is NOT unique, Finding 9) | — |
| Python | Loaded via join in `load_orders()`/`load_data()` | — |
| Power BI (planned) | Products dimension table, related to `orders` via `product_key` | **Lineage risk to watch:** if Power BI's own import ever mis-handles a special character during a refresh, this is the specific field/bug pattern to check first, since it's already happened once in this project |

## Why This Document Exists

Two real bugs already occurred in this project's history — a date
format assumption and a quote-escaping mismatch — both caught by
validation gates built specifically to catch them (Pandera schema,
pre-commit row-count/FK checks). This lineage document exists so that
if a *third* discrepancy ever appears (e.g., a Power BI number that
doesn't match `validation_report.md`), there's a documented, ordered
list of exactly which stage to check first, rather than debugging
from scratch.
