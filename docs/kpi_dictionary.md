# KPI Dictionary

The single source of truth for every business metric in this project.
Both the SQL queries (Step 6) and the Python KPI calculations (Step 7)
implement these exact formulas — any disagreement between the two is
treated as a bug to investigate, not a rounding footnote (see
[`validation_report.md`](validation_report.md)).

---

### Revenue

**Formula:** `SUM(sales)`
**Grain:** Can be computed at any level (company, year, region,
category, customer) by adding a `GROUP BY`.
**Edge cases:** None — `sales` is never null or negative in the
cleaned data (validated by the Pandera schema in Step 3).

---

### Profit

**Formula:** `SUM(profit)`
**Edge cases:** `profit` **can legitimately be negative** at the line-item
level (a loss-making sale) — this is not an error and must never be
filtered out or treated as invalid data (see
`docs/data_quality_report.md`).

---

### Profit Margin

**Formula:** `SUM(profit) / SUM(sales) * 100`
**Edge cases:** Guard against division by zero when `SUM(sales) = 0`
for a given group (shouldn't occur in this dataset, but the code
guards it anyway — `NULLIF` in SQL, explicit zero-check in Python).
**Common mistake to avoid:** This is **not** the average of each
line item's individual margin (`AVG(profit/sales)`) — it's the ratio
of *summed* profit to *summed* sales. The two formulas give different
(and both defensible) answers; this project always uses the summed
version, since it correctly weights larger orders more heavily rather
than treating a $10 order and a $10,000 order as equally important to
the average.

---

### Average Order Value (AOV)

**Formula:** `SUM(sales) / COUNT(DISTINCT order_id)`
**Critical detail:** The `orders` table's grain is the order **line
item**, not the whole order — an order with 3 products spans 3 rows.
Using `COUNT(*)` instead of `COUNT(DISTINCT order_id)` would
understate AOV by counting each order multiple times. This is the
single most common way this KPI gets computed wrong.

---

### Customer Lifetime Value (CLV)

**Formula (as implemented in this project):** `SUM(sales)` per
`customer_id`, across their entire order history in the dataset
(2011–2014).
**Explicitly NOT implemented here:** a predictive/forward-looking CLV
model (e.g. estimating future value from purchase patterns). This
project uses a **historical, realized-value** definition because the
dataset is a fixed historical window, not a live, ongoing
relationship where forecasting future purchases would be meaningful.
This distinction is stated explicitly so "CLV" in this project is
never mistaken for a predictive model.

---

### Repeat Customer Rate

**Formula:** `(customers with COUNT(DISTINCT order_id) > 1) / (total customers) * 100`
**Edge cases:** A customer with exactly 1 order counts as "one-time,"
never as "repeat" — the threshold is strictly greater than 1, not
greater than or equal to.

---

### Year-over-Year (YoY) Growth

**Formula:** `(current_year_value - prior_year_value) / prior_year_value * 100`
**Edge cases:** The first year in the dataset (2011) has **no** prior
year to compare against — YoY growth is undefined (`NULL`/`NaN`) for
that year, not zero. Treating it as zero would falsely imply flat
growth in a year where no comparison is possible.
**Applies to:** revenue, profit, and (in principle) any other
additive metric, computed per period (year, quarter, or month).

---

### Estimated Cost of Discounting

**Formula:** `SUM(sales / (1 - discount) - sales)` for rows where
`discount > 0`.
**Explicitly labeled an estimate, not a fact:** the source data has
no separate "list price" field, so this backs into an implied
full-price value from the discounted `sales` amount and the
`discount` rate. See `docs/sql_analysis/05_operations_finance_queries.md`
(FIN-04) for the full disclosure of this methodology.

---

### Shipping Cost as % of Revenue

**Formula:** `SUM(shipping_cost) / SUM(sales) * 100`
**Used for:** comparing logistics cost burden across markets/ship
modes — see `docs/business_recommendations.md`, Recommendation #8.

---

## Where Each KPI Is Computed and Verified

| KPI | SQL Query (Step 6) | Python Implementation (Step 7) | Cross-Validated? |
|---|---|---|---|
| Revenue / Profit / Margin / AOV | EXEC-01 | `calculate_kpis.py::company_snapshot()` | ✅ see `validation_report.md` |
| YoY Growth | EXEC-02 | `calculate_kpis.py::yoy_growth()` | ✅ |
| CLV (top customers) | CUSTOMER-01 | `calculate_kpis.py::customer_lifetime_value()` | ✅ |
| Repeat Customer Rate | CUSTOMER-02 | `calculate_kpis.py::repeat_customer_rate()` | ✅ |
| Estimated Discount Cost | FIN-04 | `calculate_kpis.py::estimated_discount_cost()` | ✅ |

Every KPI implemented in Python is deliberately re-derived
independently (via Pandas, reading from the same PostgreSQL database
— not copy-pasting the SQL result), specifically so that agreement
between the two proves the formula and the data pipeline are both
correct, rather than one script just trusting the other's arithmetic.
