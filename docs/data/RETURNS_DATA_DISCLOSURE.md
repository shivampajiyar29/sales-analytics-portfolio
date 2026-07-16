# ⚠️ Returns Data Disclosure — Synthetic, Not Real

## Short version

**The Returns data in this project is synthetically generated, not
sourced from real transactions.** It exists to demonstrate database
schema design and SQL/analysis patterns for a Returns table — it does
**not** represent GlobalMart's actual return behavior.

Every consumer of this data — SQL query, Python script, Power BI page
— must either filter on `is_synthetic = TRUE`/label it visibly, or
inherit a visible label from an upstream layer that already does.

## Why synthetic data was needed

The Global Superstore dataset we sourced (see
[`docs/data_quality_report.md`](../data_quality_report.md), Finding 8)
is a single flat Orders table. Publicly available "Returns" files
associated with this same dataset name use a **different, incompatible
Order ID scheme** than our Orders data — attempting to join them would
either silently produce zero matches or, worse, coincidentally match
the wrong rows. Rather than force a broken join or drop the Returns
table from the project entirely, we generate a Returns table with:

- **Real Order IDs** (sampled from our actual cleaned Orders data —
  every `order_id` in the Returns table genuinely exists in Orders)
- **A documented, reproducible method** (fixed random seed, disclosed
  sampling rate)
- **Permanent, structural labeling** that survives being loaded into
  PostgreSQL or visualized in Power BI

## How it was generated

- Script: [`python/scripts/generate_synthetic_returns.py`](../../python/scripts/generate_synthetic_returns.py)
- Method: random sample of ~2.1% of unique `order_id` values from
  cleaned Orders data, flagged as returned
- Random seed: `42` (fixed, for reproducibility)
- Rate justification: a **plausible order of magnitude only**,
  referenced from a separately published Global Superstore workbook
  reporting 1,079 returned rows out of 51,290 orders (≈2.1%) — this is
  used as a realistic starting point, not a verified fact about our
  specific sourced file.

## How the label is enforced at every layer

| Layer | How the disclosure is preserved |
|---|---|
| File name | `returns_SYNTHETIC.csv` (uppercase, unmissable) |
| Column | `is_synthetic = True` on every row |
| Column | `data_source` spells out the method in plain text on every row |
| Database (Step 5) | Loaded into a table named `returns_synthetic`, with the same boolean column preserved as a `NOT NULL` constraint |
| SQL queries (Step 6) | Any query touching Returns includes a comment noting the data is synthetic |
| Power BI (Steps 8–9) | Any visual using Returns data includes a visible caption: "Returns data is simulated for demonstration purposes" |
| README (Step 10) | This limitation is stated explicitly in the main project README, not buried in a sub-document |

## What this means for interview conversations

If asked about the Returns analysis in this project, the honest and
correct answer is:

> "The public dataset I used didn't include real, joinable Returns
> data, so I was transparent about that limitation instead of
> pretending otherwise. I generated a clearly-labeled synthetic
> Returns table — real Order IDs, a documented and reproducible
> sampling method — so I could still demonstrate the schema design,
> SQL joins, and dashboard patterns a real Returns table would need,
> without misrepresenting simulated data as fact."

This is a stronger interview answer than silently including
unlabeled synthetic data, or skipping the Returns table entirely.
