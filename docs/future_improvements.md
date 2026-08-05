# Future Improvements

A prioritized, honest roadmap — not a vague "could add more features"
list. Each item states what's missing today and why it wasn't done
already (scope, data availability, or tooling), so it reads as a
considered next step rather than an afterthought.

## High Priority

**1. Real Returns data.** This project deliberately excludes Returns
(`docs/data_quality_report.md`, Finding 8) because no real,
reliably-joinable Returns data existed for the sourced dataset, and a
synthetic substitute was rejected on review. If GlobalMart were real,
the actual next step would be integrating a real returns/refunds
feed — not simulating one. This is the single most significant gap
in the current analysis, since return rate and reason codes are a
standard retail KPI this project simply cannot speak to.

**2. A/B test the discount cap recommendation.** Recommendation #1
(cap discounts at 20%) is based on historical correlation, not a
controlled experiment — the analysis shows orders discounted above
20% ran negative margins, but doesn't prove that *capping* future
discounts at 20% would recover that margin rather than simply
reducing order volume in a way that erases the benefit. A real
implementation should be piloted as an A/B test (e.g., cap enforced
in half of regions, measure the actual before/after effect) before
being rolled out company-wide.

**3. Automate the DAX validation checklist.** `docs/dax_validation.md`
is a manual checklist today, checked by hand in Power BI Desktop.
Power BI supports DAX query execution via XMLA endpoints
(Premium/PPU capacity) or via `pbi-tools`/`Tabular Editor`'s
command-line capabilities against a local `.pbix` — either could
programmatically query each measure's value and diff it against
`docs/validation_report.md`'s known-correct figures, turning a
manual click-through into an automated check. Not implemented here
because it would require tooling beyond Power BI Desktop's free tier
for a fully automated version, but a locally-scripted
`pbi-tools`-based check against the free desktop file may be
achievable and is worth investigating.

## Medium Priority

**4. Predictive Customer Lifetime Value.** `docs/kpi_dictionary.md`
explicitly defines CLV as *historical, realized* value (total sales
to date), not a forward-looking prediction — appropriate for this
project's fixed 2011-2014 historical dataset, but a live business
would want a predictive model (e.g., a simple BG/NBD or a gradient-
boosted regression on purchase recency/frequency/monetary features)
to identify *future* high-value customers before they've already
proven it through years of spend.

**5. CI/CD for the test suite.** All 41 tests currently run manually
(`pytest python/tests/`). A GitHub Actions workflow running the full
suite (including a PostgreSQL service container) on every push would
catch regressions automatically rather than relying on remembering to
run tests locally — a natural next step now that the test suite is
substantial enough to be worth automating.

**6. dbt for the transformation layer.** The SQL queries in
`sql/queries/` are currently standalone scripts, each self-contained.
A project with a longer lifespan would benefit from migrating shared
logic (e.g., the customer/product/region joins repeated across
several queries) into dbt models with built-in testing, lineage
visualization, and documentation generation — dbt's lineage graph
would also formalize what `docs/data_lineage.md` currently documents
by hand.

## Lower Priority / Exploratory

**7. Snowflake the Regions dimension.** `docs/powerbi/model_best_practices.md`
already discusses why the current flat `regions` table (rather than
separate `countries`/`states`/`cities` tables) was the right call for
this project's analytical workload — but if this schema ever needed
to support true OLTP-style transactional writes (not just analytics),
revisiting that decision toward a more normalized, snowflaked design
would be worth it.

**8. Cloud data warehouse migration.** The project currently runs
PostgreSQL locally (installed directly in this development
environment). A natural extension for a production deployment would
be migrating to a managed cloud warehouse (e.g., a free-tier Postgres
on Supabase/Neon, or a small BigQuery/Snowflake instance) so the
`.pbix` file could connect to a persistently-available database
rather than one that only exists during active development.

**9. Expand the KPI dictionary with cohort-based metrics.** Current
KPIs (revenue, margin, AOV, CLV, repeat rate) are all point-in-time
or lifetime aggregates. Cohort retention curves (grouping customers
by acquisition month/year and tracking their repeat-purchase behavior
over time) would add a genuinely different analytical dimension not
currently covered anywhere in this project.
