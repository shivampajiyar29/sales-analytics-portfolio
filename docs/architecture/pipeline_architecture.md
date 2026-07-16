# Pipeline Architecture — GlobalMart Sales Analytics

```mermaid
flowchart LR
    A[Raw CSV<br/>Global Superstore<br/>51,290 rows] -->|profile_raw_data.py| B[Data Quality Report<br/>docs/data_quality_report.md]
    B -->|informs| C[clean_data.py<br/>+ Pandera validation]
    C --> D[Cleaned CSV<br/>data/processed/]
    D -->|load_to_postgres.py| E[(PostgreSQL<br/>globalmart schema<br/>customers / products /<br/>regions / orders)]
    E -->|30+ SQL queries| F[SQL Analysis<br/>sql/queries/]
    E -->|SQLAlchemy| G[Python EDA & KPIs<br/>python/scripts/]
    G --> H[KPI Tables & Charts<br/>data/exports/]
    E -->|direct connection| I[Power BI Dashboard<br/>7 pages, DAX measures]
    H -.->|optional Excel export| I

    style A fill:#f5f5f5,stroke:#999
    style E fill:#e8f0fe,stroke:#4285f4
    style I fill:#fef3e0,stroke:#f4b400
```

## Why this shape (not something simpler)

This follows a standard **raw → validated → warehouse → analysis →
presentation** flow, the same shape used in real data teams (often
called "bronze/silver/gold" or "staging/curated/presentation"):

1. **Raw layer** (`data/raw/`) — untouched, always re-runnable from
   scratch. Never edited directly.
2. **Validation gate** — profiling and Pandera schema checks sit
   BETWEEN raw and clean, not after. Bad data is caught before it
   reaches the database, not discovered later in a dashboard.
3. **Warehouse layer** (PostgreSQL) — the single source of truth every
   downstream tool (SQL analysis, Python, Power BI) reads from. This
   avoids the common anti-pattern where Excel, Python, and a BI tool
   each reads a slightly different copy of "the data" and produces
   inconsistent numbers.
4. **Two parallel analysis paths** — SQL queries (Step 6) and Python
   EDA/KPIs (Step 7) both read from the same PostgreSQL tables, so
   their outputs should always agree. If a SQL query and a Python KPI
   calculation ever disagreed on a number, that would itself be a bug
   worth catching — this architecture makes that kind of
   cross-checking possible.
5. **Power BI connects directly to PostgreSQL**, not to a CSV export —
   so the dashboard reflects the same governed data everyone else is
   working from, and refreshing the dashboard means re-running the
   pipeline, not manually re-exporting files.
