# SQL Analysis — Regional Sales Managers

Stakeholder context: how does my region compare to others, and who
are my top customers/cities? Source file:
[`sql/queries/03_regional/regional_queries.sql`](../../sql/queries/03_regional/regional_queries.sql).

---

## REGIONAL-01: Revenue ranked within market

**Business Question:** How does each region rank within its own
market by revenue?

**SQL:** *(see source file — `DENSE_RANK() OVER (PARTITION BY market
ORDER BY revenue DESC)`)*

**Explanation:** `PARTITION BY market` is the key idea here — it
makes the ranking restart at 1 for each market independently, rather
than ranking all 18 regions globally (which would bury small markets
like Canada at the bottom regardless of how well they perform
relative to their peers).

**Output (abbreviated — EU shown in full):**
| market | region | revenue | rank_within_market |
|---|---|---|---|
| EU | Central | $1,720,554.00 | 1 |
| EU | North | $625,575.75 | 2 |
| EU | South | $591,961.63 | 3 |

**Business Insight:** EU-Central alone generates **$1.72M — nearly
3x** either of the other two EU regions. A regional manager for
EU-North or EU-South can now see precisely how much larger their
peer region is, which is a fairer comparison than being benchmarked
against total-company averages.

---

## REGIONAL-02: Year-over-Year growth by region

**Business Question:** Which regions are growing fastest, and which
are declining?

**SQL:** *(see source file — `LAG()` partitioned by region)*

**Explanation — and a real bug caught and fixed here:** An earlier
version of this query applied `WHERE order_year = 2014` in the same
query as the `LAG()` window function, and every result silently came
back `NULL`. The cause: SQL's logical execution order applies `WHERE`
**before** window functions run — filtering down to only 2014 rows
left `LAG()` with no 2013 row left to look back to. The fix:
compute growth across *all* years in an inner CTE first, then filter
to the most recent year in an *outer* query, so filtering happens
strictly after the window function already had full data to work
with. This is documented directly in the SQL file's comments so the
mistake (a genuinely common one) isn't repeated.

**Output (all 13 regions, most recent year):**
| region | 2014 revenue | yoy_growth_pct |
|---|---|---|
| **EMEA** | $301,685.99 | **+47.42%** |
| Southeast Asia | $323,068.48 | +43.50% |
| North (EU) | $429,164.09 | +40.33% |
| ... | ... | ... |
| Caribbean | $105,491.59 | +8.09% (slowest) |

**Business Insight:** Every region grew in 2014 — there's no region in
decline — but growth rates vary enormously, from +8.09% (Caribbean)
to +47.42% (EMEA). EMEA, despite being one of the smaller absolute
markets (6.38% of total revenue per EXEC-06), is now the
**fastest-growing region in the company** — worth flagging to
leadership as a market to watch and potentially invest further in.

---

## REGIONAL-03: Top customer per region

**Business Question:** Who is the single highest-revenue customer in
each region — who should regional managers be personally
relationship-managing?

**SQL:** *(see source file — `ROW_NUMBER()` partitioned by region)*

**Explanation:** `ROW_NUMBER()` (not `RANK()`) is deliberately chosen
here, because we want *exactly one* row per region even in a tie —
`RANK()` would return multiple rows for tied top customers, which
isn't what "who is THE top customer" is asking for.

**Output (top 5 of 13):**
| region | customer_name | revenue |
|---|---|---|
| Central | Tamara Chand | $27,347.31 |
| South (LATAM) | Sean Miller | $23,779.43 |
| West (US) | Raymond Buch | $14,345.28 |
| East (US) | Tom Ashbrook | $13,723.50 |
| Oceania | Dave Poirier | $11,864.15 |

**Business Insight:** Tamara Chand ($27.3K) is GlobalMart's single
highest-value customer relationship in any region, and notably more
than double the #2 customer (Sean Miller, $23.8K) — a clear candidate
for a dedicated account manager or loyalty outreach from the Central
region's team.

---

## REGIONAL-04: Top 10 cities by revenue

**Business Question:** Beyond region-level views, which specific
cities are our biggest revenue concentrations?

**SQL:** *(see source file)*

**Output (top 5 of 10):**
| city | country | revenue | order_count |
|---|---|---|---|
| New York City | United States | $256,368.12 | 450 |
| Los Angeles | United States | $175,851.33 | 384 |
| Manila | Philippines | $120,887.30 | 206 |
| Seattle | United States | $119,540.74 | 212 |
| San Francisco | United States | $112,669.09 | 265 |

**Business Insight:** New York City alone generates more revenue than
several entire regions (e.g., more than all of Canada, Caribbean, or
Central Asia). City-level concentration like this is useful for
warehouse/fulfillment location planning, not just sales strategy.

---

## REGIONAL-05: Region profit margin vs. company average

**Business Question:** Which regions are below the company's overall
profit margin, and by how much?

**SQL:** *(see source file — scalar subquery reused twice for the
company-wide benchmark)*

**Output (3 lowest, 3 highest):**
| region | region_margin_pct | vs. company (11.61%) |
|---|---|---|
| **Southeast Asia** | 2.02% | **−9.59 pts** |
| EMEA | 5.45% | −6.16 pts |
| South (LATAM) | 8.77% | −2.84 pts |
| ... | ... | ... |
| North Asia | 19.52% | +7.91 pts |
| **Canada** | 26.62% | **+15.01 pts** |

**Business Insight:** Southeast Asia stands out as a real concern —
it's a substantial region by revenue ($884K, #2 in APAC per
REGIONAL-01) but earns almost no profit margin (2.02% vs. 11.61%
company average). This combination — high revenue, weak margin — is
exactly the pattern worth an operational review (pricing, shipping
cost, or discount practices specific to that region).

---

## REGIONAL-06: Each region's share of its own market

**Business Question:** Within a market like APAC, is revenue spread
evenly across regions, or concentrated in one or two?

**SQL:** *(see source file — `SUM(sales) OVER (PARTITION BY market)`,
a window aggregate combined with a `GROUP BY` in the same query)*

**Explanation:** This combines a normal aggregate (`SUM(o.sales)`,
grouped by region) with a *window* aggregate
(`SUM(SUM(o.sales)) OVER (PARTITION BY market)`) in the same SELECT —
the outer `SUM()` operates on the already-grouped per-region totals,
letting us compute "this region's share of its market" without a
second query or a self-join back to a market-level total.

**Output (EU, most concentrated example):**
| market | region | pct_of_market |
|---|---|---|
| EU | Central | **58.56%** |
| EU | North | 21.29% |
| EU | South | 20.15% |

**Business Insight:** EU is the most concentrated market in the
company — EU-Central alone is nearly 3x the size of either other EU
region combined (58.56% of the market). By contrast, APAC and LATAM
are both fairly evenly split across their regions (roughly 20–31%
each). This tells regional leadership that EU's growth strategy and
Southeast Asia/APAC's growth strategy need to look very different —
one market has an obvious anchor region, the other doesn't.
