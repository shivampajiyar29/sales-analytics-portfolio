# GlobalMart Sales & Business Analytics Project

> End-to-end analytics engineering project: raw retail data → cleaned &
> validated data → normalized PostgreSQL database → 30+ business SQL
> queries → Python KPI/EDA layer → interactive Power BI dashboard.

**Status:** 🚧 In active development — built incrementally, step by step.

---

## Table of Contents
- [Business Scenario](docs/business_scenario.md)
- [Architecture Overview](docs/architecture/pipeline_architecture.md)
- [Data Quality Report](docs/data_quality_report.md) (raw data profiling & findings)
- Data Cleaning & Validation — [`clean_data.py`](python/scripts/clean_data.py)
- [Database Schema (ERD)](docs/architecture/erd.md), [Data Dictionary](docs/data_dictionary.md) & [Schema Classification](docs/architecture/schema_classification.md)
- ETL Loading — [`load_to_postgres.py`](python/scripts/load_to_postgres.py) & [ETL Documentation](docs/etl_documentation.md)
- [SQL Analysis](docs/sql_analysis/README.md) — 30 queries organized by stakeholder, with `EXPLAIN ANALYZE` performance notes and a [Query Catalog](docs/sql_analysis/query_catalog.md)
- [Dashboard Mapping](docs/powerbi/dashboard_mapping.md) — every query mapped to a planned Power BI visual
- [Dashboard Requirements](docs/dashboard_requirements.md), [Data Lineage](docs/data_lineage.md), [Metric Dependencies](docs/metric_dependencies.md), [Data Refresh Strategy](docs/data_refresh.md) & [DAX Validation Checklist](docs/dax_validation.md)
- [Business Recommendations](docs/business_recommendations.md) — prioritized, with expected impact
- [KPI Dictionary](docs/kpi_dictionary.md), [Validation Report](docs/validation_report.md) & [Python Performance Report](docs/python_performance_report.md)
- Python EDA & KPIs — [`calculate_kpis.py`](python/scripts/calculate_kpis.py) & [`eda_visualizations.py`](python/scripts/eda_visualizations.py) (see [Visualization Guidelines](docs/visualization_guidelines.md))
- Power BI Dashboard *(in progress — Step 9: [Page 1](docs/powerbi/pages/page1_executive_summary.md) ([Interactions](docs/powerbi/page1_interactions.md)/[Validation](docs/powerbi/page1_validation.md)), [Page 2 Sales Analysis](docs/powerbi/pages/page2_sales_analysis.md), [Page 3 Regional Analysis](docs/powerbi/pages/page3_regional_analysis.md), [Page 4 Product Analysis](docs/powerbi/pages/page4_product_analysis.md), [Page 5 Customer Analysis](docs/powerbi/pages/page5_customer_analysis.md), [Page 6 Forecasting](docs/powerbi/pages/page6_forecasting.md), [Accessibility Checklist](docs/powerbi/accessibility_checklist.md); Step 8 model complete: [Part 1](docs/powerbi/step8_part1_data_model_build_guide.md)/[Part 2](docs/powerbi/step8_part2_base_measures_guide.md)/[Part 3](docs/powerbi/step8_part3_derived_measures_guide.md), [Relationships](docs/powerbi/data_model_relationships.md), [Measure Catalog](docs/powerbi/measure_catalog.md), [Best Practices](docs/powerbi/model_best_practices.md))*
- Setup & Reproduction Instructions *(coming in Step 10)*
- Key Business Insights & Recommendations *(coming in Step 10)*
- Interview Talking Points *(coming in Step 10)*

---

## Tech Stack

| Layer | Tools (all free) |
|---|---|
| Data Cleaning & Validation | Python, Pandas, NumPy, Pandera |
| Database | PostgreSQL, SQLAlchemy |
| Analysis | SQL (joins, CTEs, window functions), Python (Matplotlib, Plotly) |
| Reporting | Excel (OpenPyXL), Power BI Desktop |
| Engineering Practices | Git, GitHub, pytest, .env config management |

## Project Structure

```
sales-analytics-portfolio/
├── config/                # DB connection config helpers
├── data/
│   ├── raw/                # Original source data (untouched)
│   ├── processed/          # Cleaned, analysis-ready data
│   └── exports/             # KPI tables, Excel reports
├── sql/
│   ├── schema/              # DDL: table creation, constraints, indexes
│   └── queries/             # 30+ business analysis queries
├── python/
│   ├── scripts/             # Production cleaning/loading/KPI modules
│   ├── notebooks/           # EDA notebooks
│   └── tests/                # pytest unit tests
├── powerbi/                 # .pbix dashboard file
├── docs/
│   ├── business_scenario.md
│   ├── architecture/         # Pipeline & ERD diagrams
│   └── screenshots/           # Dashboard screenshots
└── logs/                      # Pipeline run logs
```

*(This README will be fully expanded in the final project step with
screenshots, architecture diagrams, setup instructions, and insights.)*
