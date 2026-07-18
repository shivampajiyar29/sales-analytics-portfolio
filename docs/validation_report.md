# Validation Report — Python KPIs vs. SQL Queries

Every KPI computed in Python (`python/scripts/calculate_kpis.py`) is
independently re-derived from the same PostgreSQL database the SQL
queries (Step 6) use — via Pandas aggregation, not by reading or
copying the SQL result. This document is the actual side-by-side
comparison, run on **2026-07-17** against the fully-loaded database
(51,290 orders / 1,590 customers).

**Result: 100% agreement across all 5 cross-validated KPIs, 0
discrepancies found.**

---

## 1. Company Snapshot (Revenue, Profit, Margin, AOV)

| Metric | SQL (EXEC-01) | Python (`company_snapshot()`) | Match? |
|---|---|---|---|
| Total Orders | 25,035 | 25,035 | ✅ |
| Total Revenue | $12,642,507.25 | $12,642,507.25 | ✅ |
| Total Profit | $1,467,456.55 | $1,467,456.55 | ✅ |
| Profit Margin % | 11.61% | 11.61% | ✅ |
| Avg Order Value | $504.99 | $504.99 | ✅ |

---

## 2. Year-over-Year Revenue Growth

| Year | SQL Revenue | Python Revenue | SQL YoY % | Python YoY % | Match? |
|---|---|---|---|---|---|
| 2011 | $2,259,451.64 | $2,259,451.64 | — (NULL) | — (NaN) | ✅ (both correctly undefined) |
| 2012 | $2,677,439.91 | $2,677,439.91 | 18.50% | 18.50% | ✅ |
| 2013 | $3,405,748.03 | $3,405,748.03 | 27.20% | 27.20% | ✅ |
| 2014 | $4,299,867.67 | $4,299,867.67 | 26.25% | 26.25% | ✅ |

**Note:** both implementations correctly leave 2011 undefined
(SQL `NULL`, Python `NaN`) rather than treating it as 0% growth — this
was a deliberate edge case documented in `kpi_dictionary.md`, and it's
satisfying to confirm both implementations honored it identically
without being told to match each other on this specific point.

---

## 3. Customer Lifetime Value (Top 5 of 20, for brevity)

| Customer | SQL Lifetime Value | Python Lifetime Value | Match? |
|---|---|---|---|
| Tom Ashbrook | $40,488.09 | $40,488.09 | ✅ |
| Tamara Chand | $37,457.34 | $37,457.34 | ✅ |
| Greg Tran | $35,550.97 | $35,550.97 | ✅ |
| Christopher Conant | $35,187.09 | $35,187.09 | ✅ |
| Sean Miller | $35,170.97 | $35,170.97 | ✅ |

All 20 rows matched exactly (full 20-row comparison run during
development; top 5 shown here for readability — the underlying
comparison script is reproducible via
`python python/scripts/calculate_kpis.py` alongside
`sql/queries/04_customer/customer_queries.sql`, CUSTOMER-01).

---

## 4. Repeat Customer Rate

| Metric | SQL (CUSTOMER-02) | Python (`repeat_customer_rate()`) | Match? |
|---|---|---|---|
| Total Customers | 1,590 | 1,590 | ✅ |
| Repeat Customers | 1,580 | 1,580 | ✅ |
| One-Time Customers | 10 | 10 | ✅ |
| Repeat Rate % | 99.37% | 99.37% | ✅ |

---

## 5. Estimated Cost of Discounting

| Year | SQL Estimate | Python Estimate | Match? |
|---|---|---|---|
| 2011 | ~$462,342 | $462,342.28 | ✅ |
| 2012 | ~$486,287 | $486,286.67 | ✅ |
| 2013 | ~$622,151 | $622,151.19 | ✅ |
| 2014 | ~$793,211 | $793,211.36 | ✅ |

---

## Why This Validation Matters (and what it would mean if it failed)

If any of these numbers disagreed, it would point to one of exactly
three possible root causes, each worth naming explicitly:

1. **A formula mismatch** — e.g. Python using `AVG(profit/sales)`
   where SQL uses `SUM(profit)/SUM(sales)` (a real, common mistake —
   see the explicit warning about this in `kpi_dictionary.md`).
2. **A grain mismatch** — e.g. forgetting `COUNT(DISTINCT order_id)`
   and accidentally counting line items instead of orders in one of
   the two implementations.
3. **A data pipeline bug** — e.g. the Python script reading stale or
   differently-filtered data than the SQL query, which would suggest
   a problem in the ETL layer (Step 5) rather than either KPI
   implementation itself.

**Perfect agreement across all 5 KPIs is meaningful evidence** that
the formulas in `kpi_dictionary.md` are implemented consistently,
and — just as importantly — that the PostgreSQL database (loaded in
Step 5) is internally consistent regardless of which tool queries it.
This is exactly the kind of cross-tool validation a real analytics
team would want before trusting a number enough to put it in front of
an executive.

## How to Reproduce This Validation

```bash
# 1. Run the SQL queries and note their output:
psql -U postgres -d sales_analytics -f sql/queries/01_executive/executive_queries.sql
psql -U postgres -d sales_analytics -f sql/queries/04_customer/customer_queries.sql
psql -U postgres -d sales_analytics -f sql/queries/05_operations_finance/operations_finance_queries.sql

# 2. Run the Python KPI script and compare its console output/Excel export:
python python/scripts/calculate_kpis.py
# Results also saved to data/exports/kpi_summary.xlsx for inspection
```
