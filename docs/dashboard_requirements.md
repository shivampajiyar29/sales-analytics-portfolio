# Dashboard Requirements Specification

A formal requirements document, written the way a BI developer would
receive one from a stakeholder — before opening Power BI Desktop, not
reconstructed afterward to match whatever got built.

## Purpose

Give GlobalMart's stakeholders (per `docs/business_scenario.md`) a
self-service dashboard so they stop requesting one-off spreadsheet
reports and can answer their own recurring questions.

## Scope

**In scope:** 7 pages — Executive Summary, Sales Analysis, Regional
Analysis, Product Analysis, Customer Analysis, Forecasting, KPI
Tracking — covering Orders, Customers, Products, and Regions.

**Explicitly out of scope:** Returns/refund analysis. This project
deliberately excludes Returns entirely (no real, joinable Returns
data exists for the sourced dataset, and a synthetic substitute was
considered and rejected — see `docs/data_quality_report.md`, Finding
8). Any stakeholder request for a returns-rate visual should be
declined with this documented reasoning, not silently ignored.

## Functional Requirements

| ID | Requirement | Source |
|---|---|---|
| FR-1 | Every page must load with a default (unfiltered) view showing company-wide totals | `docs/business_scenario.md` |
| FR-2 | Slicers for Year, Region/Market, Category, and Segment must be available and synced across relevant pages | `docs/powerbi/dashboard_mapping.md` |
| FR-3 | Drill-through: Executive Summary's sub-category chart → Product Analysis page | `dashboard_mapping.md`, Page 1 |
| FR-4 | Drill-through: Regional Analysis's top-customer table → Customer Analysis page | `dashboard_mapping.md`, Page 3 |
| FR-5 | Bookmark toggle on the Sales Analysis discount chart, switching between $ and % framing | `dashboard_mapping.md`, Page 2 |
| FR-6 | Dynamic page titles reflecting active slicer state (e.g. "Revenue: $X" updates live) | `dashboard_mapping.md` |
| FR-7 | Tooltips on every chart must show at minimum: the underlying metric value and its unit ($ or %) | `visualization_guidelines.md` |
| FR-8 | The Forecasting page must use Power BI's built-in Forecast analytics feature on the monthly revenue trend | `dashboard_mapping.md`, Page 6 |
| FR-9 | Every KPI displayed must exactly match the value in `docs/validation_report.md` (within DAX's floating-point rounding) | `dax_validation.md` |
| FR-10 | The Customer Analysis scatter plot must visually separate customers with negative margin using a distinct color, consistent with `visualization_guidelines.md`'s red/green rule | `dashboard_mapping.md`, Page 5 |

## Non-Functional Requirements

| ID | Requirement | Rationale |
|---|---|---|
| NFR-1 | Must run entirely on **Power BI Desktop (free)** — no Power BI Pro/Premium features required for core functionality | Project constraint: free tools only |
| NFR-2 | Data model must use **Import mode**, not DirectQuery | See `docs/data_refresh.md` for the full decision rationale |
| NFR-3 | No 3D chart effects anywhere in the report | `visualization_guidelines.md` |
| NFR-4 | Color palette must exactly match the hex values in `visualization_guidelines.md`, applied via a custom Power BI theme JSON | Visual consistency between Python EDA charts and Power BI |
| NFR-5 | Visual load/refresh should feel instantaneous for a single-user Desktop session (no formal SLA — this is a portfolio project, not a production system with concurrent users) | Right-sized expectation for the actual deployment context |

## Data Requirements

- Tables needed: `customers`, `products`, `regions`, `orders` (from
  `globalmart` schema — see `docs/architecture/erd.md`)
- A **Date dimension table** must be created in Power BI (not present
  in the source schema) to support time-intelligence DAX functions —
  see `docs/metric_dependencies.md`
- No Returns table (see Scope, above)

## Acceptance Criteria (per page)

Each of the 7 pages is considered "done" when:
1. Every visual listed for that page in `dashboard_mapping.md` is present.
2. Every KPI/measure value has been checked against `dax_validation.md`'s checklist and matches.
3. All slicers/filters listed in FR-2 function and cross-filter correctly.
4. The page's dynamic title (FR-6) updates correctly when a slicer changes.

## Explicit Constraint: What This Project Can and Cannot Automate

Power BI Desktop is GUI-only software (Windows/Mac) and cannot be
scripted or run headlessly in this project's Linux development
environment. This document, `dax_validation.md`, and the full DAX
measure library (Step 8) constitute a complete, precise build
specification — but the actual `.pbix` file must be assembled by
following that specification in a real Power BI Desktop installation.
This is disclosed explicitly here rather than implied, consistent
with this project's approach to every other tooling limitation
encountered so far (e.g., Plotly's Chrome dependency in Step 7).
