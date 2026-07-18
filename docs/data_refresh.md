# Data Refresh Strategy

## Import Mode vs. DirectQuery — Decision: **Import**

| Factor | Import | DirectQuery | Decision driver |
|---|---|---|---|
| Data volume | 51,290 fact rows + ~16K dimension rows — trivially small for Import | No benefit at this scale | Import wins |
| Query performance | All 30 queries in `query_catalog.md` run in under 200ms *against Postgres* — Import mode caches this in-memory, making Power BI visuals even faster | Every visual interaction re-queries Postgres live, adding network latency on top of the ~58ms average query time | Import wins |
| Offline use | Works fully offline once loaded — no live database connection required to open/use the report | Requires the PostgreSQL server running and reachable at all times, including for anyone else opening the file | Import wins — a portfolio project shouldn't require the reviewer to have PostgreSQL running |
| DAX time-intelligence functions | Fully supported | Some restrictions apply in DirectQuery mode depending on the DAX function | Import wins |
| Data freshness | Only as fresh as the last manual refresh | Always live | DirectQuery would win *if* live freshness mattered — it doesn't for a historical 2011–2014 dataset |

**Conclusion:** Import mode is the correct choice here specifically
*because* the dataset is small and historical — DirectQuery's main
advantage (always-live data) has no value against a fixed 2011–2014
dataset, while Import's advantages (speed, offline use, full DAX
support) all directly apply.

## Refresh Cadence

**In Power BI Desktop (free, this project's actual tooling):**
refresh is manual — clicking "Refresh" re-runs the import query
against PostgreSQL and reloads all four tables. This is triggered
after re-running the ETL pipeline (Step 5) when the underlying data
changes.

**What a production refresh schedule would look like (disclosed for
completeness, NOT implemented here):** a real production deployment
would typically run the ETL pipeline (Steps 3 and 5) on a schedule
(e.g., nightly), then trigger a Power BI dataset refresh via the
**Power BI Service** with a **scheduled refresh** configured against
an **On-premises Data Gateway** (required to let the cloud service
reach a local/on-prem PostgreSQL instance).

**Explicit cost disclosure:** scheduled refresh via the Power BI
Service, and the On-premises Data Gateway needed to reach a local
database, both require at least a **Power BI Pro license** (not
covered by the free Desktop application this project commits to
using). This project deliberately stays within Power BI Desktop's
free tier throughout, per the original tooling constraint — so
automatic scheduled refresh is explicitly **out of scope** and
manual refresh is the documented, correct approach here, not a
shortcut taken by omission.

## Incremental Refresh

**Not implemented, and not needed at this data volume.** Incremental
refresh (only reloading new/changed partitions instead of the full
table) exists to solve a problem — slow full refreshes on very large
fact tables — that doesn't apply here: reloading all 51,290+16,177
rows takes seconds, not the many minutes/hours incremental refresh is
designed to address. Documented here so its absence reads as a
deliberate, evaluated decision rather than an oversight.

## Refresh Failure Handling

If a manual refresh fails (e.g., PostgreSQL isn't running, or a
schema change breaks a query), Power BI Desktop surfaces the error
directly in the Power Query Editor with the failing step highlighted
— the response is to check, in order:
1. Is PostgreSQL running? (`service postgresql status`, per this
   project's own development workflow)
2. Did the ETL pipeline (Step 5) complete successfully and pass its
   own validation gate? (Check `logs/load_to_postgres.log`)
3. Has the schema changed in a way that breaks the Power Query M
   code's expected column names? (Cross-check against
   `docs/data_dictionary.md`)

This mirrors the same "check the pipeline stages in order" principle
established in `docs/data_lineage.md`.
