# GlobalMart Sales & Business Analytics Platform

**An end-to-end analytics engineering project**: raw retail data →
validated PostgreSQL data warehouse → 30 stakeholder-organized SQL
queries → independently cross-validated Python KPIs → a fully
specified 7-page Power BI dashboard — with every number checked
against at least two other tools before being trusted.

Built as if hired as the first analyst at a mid-size retailer with no
single source of truth for sales performance. See
[`docs/business_scenario.md`](docs/business_scenario.md) for the full
scenario this project was built against.

📄 **[One-page project summary (PDF)](docs/GlobalMart_Analytics_Project_Summary.pdf)** — a scannable recruiter-facing artifact, generated from [`python/scripts/generate_recruiter_summary.py`](python/scripts/generate_recruiter_summary.py).

---

## Table of Contents

- [Executive Summary](#executive-summary)
- [Architecture Diagram](#architecture-diagram)
- [Tech Stack](#tech-stack)
- [Business Problem](#business-problem)
- [Dataset](#dataset)
- [Project Workflow](#project-workflow)
- [SQL Analysis](#sql-analysis)
- [Python Validation](#python-validation)
- [Power BI Dashboard](#power-bi-dashboard)
- [Business Insights](#business-insights)
- [Recommendations](#recommendations)
- [Dashboard Screenshots](#dashboard-screenshots)
- [How to Run](#how-to-run)
- [Project Structure](#project-structure)
- [Key Design Decisions](#key-design-decisions)
- [Testing & Validation](#testing--validation)
- [Lessons Learned](#lessons-learned)
- [Future Improvements](#future-improvements)
- [Interview Talking Points](#interview-talking-points)

---

## Executive Summary

GlobalMart's leadership had no consistent source of truth for sales
performance — different teams pulled different numbers from
spreadsheets that never quite agreed. This project builds that source
of truth from scratch: a cleaned, validated PostgreSQL data warehouse
feeding 30 business-focused SQL queries, an independent Python KPI
layer, and a 7-page Power BI dashboard — with **every KPI
cross-validated across SQL, Python, and (per a documented,
build-it-yourself specification) DAX**, not just computed once and
trusted.

**The single highest-impact finding:** orders discounted above 20%
run a **−51.27% profit margin**, and the 30%+ discount bracket alone
accounts for an estimated **$793,530 in lost profit in 2014** — more
than half of total company profit that year. This became
Recommendation #1 of 10 in [`docs/business_recommendations.md`](docs/business_recommendations.md).

**Status:** Complete. Data pipeline, PostgreSQL warehouse, 30 SQL
queries, Python KPI/EDA validation, and the Power BI dashboard are
all built and working — see [Dashboard Screenshots](#dashboard-screenshots)
for the real, live dashboard. The full 7-page design specification
(wireframes, DAX, interactions, validation checklists) remains
available in [`docs/powerbi/`](docs/powerbi/) for anyone extending
the build.

---

## Architecture Diagram

```mermaid
flowchart LR
    A[Raw CSV<br/>51,290 rows] -->|profile_raw_data.py| B[Data Quality Report]
    B -->|clean_data.py + Pandera| C[Cleaned CSV]
    C -->|load_to_postgres.py<br/>ETL, transactional| D[(PostgreSQL<br/>star schema)]
    D -->|30 SQL queries| E[SQL Analysis]
    D -->|SQLAlchemy| F[Python KPIs & EDA]
    D -->|Import mode| G[Power BI<br/>7 pages, 12 DAX measures]
    E -.cross-validated against.-> F
    F -.cross-validated against.-> G

    style A fill:#f5f5f5,stroke:#999
    style D fill:#e8f0fe,stroke:#4285f4
    style G fill:#fef3e0,stroke:#f4b400
```

Full detail: [`docs/architecture/pipeline_architecture.md`](docs/architecture/pipeline_architecture.md) · [`docs/architecture/erd.md`](docs/architecture/erd.md) (database ERD) · [`docs/powerbi/data_model_relationships.md`](docs/powerbi/data_model_relationships.md) (Power BI model)

---

## Tech Stack

| Layer | Tools (all free) |
|---|---|
| Data Cleaning & Validation | Python, Pandas, NumPy, Pandera |
| Database | PostgreSQL, SQLAlchemy |
| Analysis | SQL (joins, CTEs, window functions), Python (Matplotlib, Plotly) |
| Reporting | Excel (OpenPyXL), Power BI Desktop |
| Engineering Practices | Git, GitHub, pytest (41 tests), `.env` config management, CI-ready structure |

---

## Business Problem

**GlobalMart** sells Furniture, Office Supplies, and Technology
across 147 countries. Leadership, sales, regional managers, and
marketing each track performance independently, with no shared,
trusted numbers. This project answers each stakeholder's real
question — see [`docs/business_scenario.md`](docs/business_scenario.md)
for the full stakeholder table (CEO, VP Sales, Regional Managers,
Marketing, Operations/Logistics, Finance) and the specific questions
this project was built to answer for each.

---

## Dataset

The **Global Superstore** dataset — 51,290 order line items,
2011–2014, 147 countries, verified against multiple independent
public sources before use. Two real data quality issues were found
and documented before any analysis began — see
[`docs/data_quality_report.md`](docs/data_quality_report.md) for the
full profiling writeup, including a date-format bug and a
duplicated-key issue that directly shaped the database schema design.

**Notably, this dataset has no reliable Returns data** — rather than
fabricate it, Returns was explicitly excluded from this project's
scope (`docs/data_quality_report.md`, Finding 8).

---

## Project Workflow

Built incrementally over 10 steps, each validated before moving to
the next:

| Step | What | Key Artifact |
|---|---|---|
| 1–2 | Project setup, dataset acquisition, raw data profiling | [`data_quality_report.md`](docs/data_quality_report.md) |
| 3 | Data cleaning & Pandera validation | [`clean_data.py`](python/scripts/clean_data.py) |
| 4 | Normalized PostgreSQL star schema | [`erd.md`](docs/architecture/erd.md), [`schema_classification.md`](docs/architecture/schema_classification.md) |
| 5 | Transactional ETL load | [`etl_documentation.md`](docs/etl_documentation.md) |
| 6 | 30 SQL queries by stakeholder | [`sql_analysis/README.md`](docs/sql_analysis/README.md) |
| 7 | Python KPIs, EDA, cross-validation | [`validation_report.md`](docs/validation_report.md) |
| 8 | Power BI data model + 12 DAX measures | [`measure_catalog.md`](docs/powerbi/measure_catalog.md) |
| 9 | 7-page dashboard specification | [`dashboard_mapping.md`](docs/powerbi/dashboard_mapping.md) |
| 10 | This README + final polish | — |

---

## SQL Analysis

**30 queries**, organized by **stakeholder** (Executive, Sales,
Regional, Customer, Operations/Finance) rather than by SQL feature —
each with a Business Question, the SQL, a plain-language Explanation,
real Output run against the live database, and a Business Insight.
3 advanced queries include `EXPLAIN ANALYZE` execution-plan
walkthroughs.

- [Full index, all 30 queries](docs/sql_analysis/README.md)
- [Query Catalog](docs/sql_analysis/query_catalog.md) — difficulty, concepts, **measured** execution time (avg 58ms) for every query
- [Query Performance Notes](docs/sql_analysis/query_performance_notes.md) — `EXPLAIN ANALYZE` deep dives

---

## Python Validation

Every KPI is **independently re-derived in Pandas** — not copied from
SQL results — reading from the same PostgreSQL database. All 5
cross-validated KPIs matched SQL exactly, including a subtle edge
case both implementations handled identically (2011's YoY growth
correctly returns undefined/blank, not 0%).

- [KPI Dictionary](docs/kpi_dictionary.md) — exact formula for every metric
- [Validation Report](docs/validation_report.md) — the actual side-by-side SQL vs. Python comparison
- [Python Performance Report](docs/python_performance_report.md) — measured execution time/memory; found database I/O, not computation, is the real bottleneck (56% of runtime)
- [`calculate_kpis.py`](python/scripts/calculate_kpis.py) · [`eda_visualizations.py`](python/scripts/eda_visualizations.py)

---

## Power BI Dashboard

**Design specification: 7 pages** (wireframes, exact visuals, DAX,
interactions, conditional formatting, tooltips, mobile layout, and a
validation checklist for every page) — see
[Dashboard Design Principles](#key-design-decisions) below for the
philosophy behind what made the final cut. **The built dashboard**
(`powerbi/GlobalMart_Analytics.pbix`) consolidates these into 5 pages
— see [Dashboard Screenshots](#dashboard-screenshots) for the real,
live result.

| Page (spec) | Business Question | Spec |
|---|---|---|
| 1. Executive Summary | Are we growing, and where does profit come from? | [spec](docs/powerbi/pages/page1_executive_summary.md) |
| 2. Sales Analysis | Which discounts/shipping choices hurt profitability? | [spec](docs/powerbi/pages/page2_sales_analysis.md) |
| 3. Regional Analysis | Where should regional investment focus? | [spec](docs/powerbi/pages/page3_regional_analysis.md) |
| 4. Product Analysis | Which categories/sub-categories need attention? | [spec](docs/powerbi/pages/page4_product_analysis.md) |
| 5. Customer Analysis | Does high revenue mean high value? (No.) | [spec](docs/powerbi/pages/page5_customer_analysis.md) |
| 6. Forecasting | What does the trend suggest for planning? | [spec](docs/powerbi/pages/page6_forecasting.md) |
| 7. KPI Tracking | Are unit economics stable over time? | [spec](docs/powerbi/pages/page7_kpi_tracking.md) |

Model & measures: [Data Model Relationships](docs/powerbi/data_model_relationships.md) · [Measure Catalog](docs/powerbi/measure_catalog.md) (12 core + 4 page-specific measures) · [Model Best Practices](docs/powerbi/model_best_practices.md) · [DAX Validation Checklist](docs/dax_validation.md) · [Accessibility Checklist](docs/powerbi/accessibility_checklist.md)

---

## Business Insights

1. **Discounting above 20% destroys profit.** The 30%+ discount
   bracket runs a −51.27% margin — a $793,530 loss in 2014 alone.
2. **Revenue doesn't equal value.** Two of the top-20 customers by
   lifetime revenue (Sean Miller, Becky Martin) are actually
   unprofitable once margin is considered.
3. **Growth came from volume, not spend.** Average Order Value stayed
   flat (~$500) across 4 years and every segment while revenue nearly
   doubled — entirely from more orders, not bigger ones.
4. **Product concentration is real and measurable.** The top 10% of
   products (378 of 3,788) generate 50.73% of total revenue — verified
   directly against the database, not assumed.
5. **EMEA is the fastest-growing region** (+47.42% YoY) despite being
   one of the smaller markets — an easy-to-miss opportunity if only
   absolute revenue is tracked.
6. **Southeast Asia combines meaningful revenue with the weakest
   margin in the company** (2.02% vs. 11.61% company average) — a
   specific, actionable red flag, not general underperformance.

Full detail with SQL/Python sources for every claim: [`docs/sql_analysis/README.md`](docs/sql_analysis/README.md)

---

## Recommendations

10 prioritized recommendations, each tracing to a specific query and
carrying an explicit expected-impact estimate — full detail in
[`docs/business_recommendations.md`](docs/business_recommendations.md).

| Priority | Recommendation | Expected Impact |
|---|---|---|
| High | Cap discounts at 20% | ~$793K/yr recoverable |
| High | Review Tables sub-category pricing | Eliminate ~$64K annual loss |
| High | Margin-based (not revenue-based) customer tiering | Prevents unprofitable "VIP" treatment |
| Medium | Invest in EMEA while growth is strong | Compounding growth capture |
| Medium | Operational review of Southeast Asia economics | Margin recovery on $884K base |

---

## Dashboard Screenshots

The dashboard is built and live — 5 pages in Power BI Desktop,
connected to the PostgreSQL warehouse described above. Every number
shown below matches the validated figures throughout this project
(e.g. $12.64M revenue, 11.61% margin, 1,590 customers, 99.37% repeat
rate) — nothing here is a mockup.

**Note on scope:** the original design specified 7 pages
([`docs/powerbi/dashboard_mapping.md`](docs/powerbi/dashboard_mapping.md));
the built version consolidates these into 5 (Executive Overview,
Sales Performance, Regional Analysis, Customer Analysis, Operations &
Finance) — a reasonable simplification for the final build.

| | |
|---|---|
| ![Executive Overview](docs/screenshots/01_Executive_Overview.png) **Executive Overview** — company-wide KPIs, revenue/profit trend, category mix, regional map, top products | ![Sales Performance](docs/screenshots/02_Sales_Performance.png) **Sales Performance** — revenue by category/sub-category, monthly trend |
| ![Regional Analysis](docs/screenshots/03_Regional_Analysis.png) **Regional Analysis** — revenue & profit by market, country-level breakdown | ![Customer Analysis](docs/screenshots/04_Customer_Analysis.png) **Customer Analysis** — repeat rate, segment revenue, profitability scatter, top 10 customers |
| ![Operations & Finance](docs/screenshots/05_Operations_Finance.png) **Operations & Finance** — profit by category, discount cost, shipping cost by mode, profit by order priority | |

*One known nuance worth flagging honestly: the "YoY Revenue Growth %"
card on the Sales Performance page shows `(Blank)` when unfiltered —
this is expected DAX behavior (`SAMEPERIODLASTYEAR` needs a specific
year in context to compare against; an all-years aggregate has no
single "current period"), not a bug. Selecting a specific year in the
slicer resolves it. Documented per this project's practice of noting
what's true rather than glossing over it.*

---

## How to Run

```bash
# 1. Clone and set up the environment
git clone <repo-url> && cd sales-analytics-portfolio
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt

# 2. Configure database credentials
cp .env.example .env   # edit with your local PostgreSQL credentials

# 3. Create the database and schema
createdb sales_analytics
psql -d sales_analytics -f sql/schema/01_create_tables.sql
psql -d sales_analytics -f sql/schema/02_create_indexes.sql

# 4. Run the entire pipeline with one command
python python/scripts/run_pipeline.py
# Cleans data -> loads PostgreSQL -> calculates KPIs -> generates charts
# Completes in ~37 seconds; every stage's own validation gate still applies

# 5. Run the test suite
pytest python/tests/    # 41 tests

# 6. Explore the 30 SQL queries directly
psql -d sales_analytics -f sql/queries/01_executive/executive_queries.sql

# 7. Open the Power BI dashboard
# The built dashboard lives at powerbi/GlobalMart_Analytics.pbix -- open
# in Power BI Desktop (free) and point it at your local PostgreSQL instance.
# Full 7-page design spec (if extending the build): docs/powerbi/
```

---

## Project Structure

```
sales-analytics-portfolio/
├── config/                # DB connection config (reads .env)
├── data/
│   ├── raw/                 # Original source data (untouched)
│   ├── processed/           # Cleaned, analysis-ready data
│   └── exports/              # KPI Excel workbook, charts (PNG/HTML)
├── sql/
│   ├── schema/                # DDL: tables, indexes
│   └── queries/                # 30 queries, organized by stakeholder
├── python/
│   ├── scripts/                 # Cleaning, ETL, KPIs, EDA, benchmarking, orchestration
│   ├── utils/                    # Shared: chart export, contrast checker
│   └── tests/                     # 41 tests
├── powerbi/
│   ├── power_query/                # M scripts for data import
│   └── dax/                         # Base + derived measure libraries
├── docs/
│   ├── business_scenario.md, business_recommendations.md
│   ├── data_quality_report.md, data_dictionary.md, data_lineage.md
│   ├── kpi_dictionary.md, validation_report.md, python_performance_report.md
│   ├── lessons_learned.md, future_improvements.md, interview_talking_points.md
│   ├── architecture/                 # ERD, pipeline diagrams, schema classification
│   ├── sql_analysis/                  # All 30 queries, catalog, performance notes
│   ├── powerbi/                        # Page specs, wireframes, build guides
│   └── screenshots/                     # Dashboard screenshots (see checklist)
└── README.md                              # This file
```

---

## Key Design Decisions

The database is a **hybrid**: a star-schema topology (one fact table,
three dimensions) built from individually normalized tables — full
reasoning in [`docs/architecture/schema_classification.md`](docs/architecture/schema_classification.md).
Two surrogate keys exist specifically because testing the real data
proved the natural key alternative wasn't reliable (`product_id`
reused across 457 products; `country` doesn't uniquely determine
`region`/`market`) — decisions justified by evidence, documented in
[`docs/data_quality_report.md`](docs/data_quality_report.md).

**Dashboard Design Principles** (the philosophy behind all 7 Power BI
pages):

1. **Reuse validated measures instead of duplicating logic.** 12 core
   DAX measures power the majority of all 7 pages — Pages 4, 5, and 7
   needed **zero new measures**. Where a new measure was genuinely
   needed, it was built to delegate to an existing one rather than
   re-deriving the calculation independently.
2. **Include only visuals that support a documented business
   recommendation.** Every visual traces to a specific finding in
   `docs/sql_analysis/` and a numbered recommendation in
   `docs/business_recommendations.md`.
3. **Remove visuals tagged `[Duplicate insight]`, `[Low
   actionability]`, or `[Tool limitation]`.** Roughly a dozen
   originally-planned visuals were cut across Pages 2–7, each with a
   one-line documented reason — e.g., Order Priority (Page 2) and
   Segment Performance (Page 5) were both cut for the *same*
   underlying reason (margin doesn't meaningfully vary by that
   dimension), applied consistently rather than as one-off calls.
4. **Keep business questions and evidence at the center of every
   page.** Each page spec opens with a Business Summary (Question →
   Findings → Recommendation) before any chart type or DAX is
   discussed — every quoted number was verified against the live
   database before being written down.

---

## Testing & Validation

**41 automated tests** (`pytest python/tests/`) covering: date-format
regression, cleaning pipeline edge cases, live-database schema
constraints (foreign keys, CHECK constraints actually rejecting bad
data), ETL transaction rollback (deliberately forced, not just
assumed to work), KPI formula edge cases (profit margin must use
summed ratios, not averaged ratios; YoY growth must be undefined, not
zero, in its first period), chart export, and WCAG contrast ratios.

Beyond automated tests: [`docs/validation_report.md`](docs/validation_report.md)
(SQL vs. Python, 100% agreement) and [`docs/dax_validation.md`](docs/dax_validation.md)
(a 15-row checklist for manually confirming DAX measures match once
built in Power BI Desktop).

---

## Lessons Learned

Real bugs, real decisions — not generic takeaways. Highlights: a date
format assumption caught only because profiling ran before cleaning;
an ETL bug (product names with embedded quotes corrupted by a
`COPY` format mismatch) caught by the pipeline's own validation gate;
choosing to remove Returns from scope entirely rather than generate
even clearly-labeled synthetic data.

Full writeup: [`docs/lessons_learned.md`](docs/lessons_learned.md)

---

## Future Improvements

Prioritized and honest about why each item isn't done yet: real
Returns data integration, A/B testing the discount-cap recommendation
before full rollout, automating the DAX validation checklist, a
predictive (not just historical) CLV model, and CI/CD for the test
suite.

Full roadmap: [`docs/future_improvements.md`](docs/future_improvements.md)

---

## Interview Talking Points

A spoken 5-minute walkthrough script — business problem, architecture,
one key technical decision worth going deep on, validation strategy,
business insights, and what I'd improve next — plus anticipated
follow-up questions with prepared answers.

Full script: [`docs/interview_talking_points.md`](docs/interview_talking_points.md)


![Python](https://img.shields.io/badge/Python-3.12-blue?logo=python)

![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-blue?logo=postgresql)

![Power%20BI](https://img.shields.io/badge/Power%20BI-Dashboard-yellow?logo=powerbi)

![SQL](https://img.shields.io/badge/SQL-30%20Queries-green)

![Pytest](https://img.shields.io/badge/pytest-41%20Tests-success)
![Pytest](https://img.shields.io/badge/pytest-41%20Tests-success)