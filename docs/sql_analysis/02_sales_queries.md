# SQL Analysis — VP of Sales

Stakeholder context: which products/categories underperform, and where
is discounting quietly destroying margin? Source file:
[`sql/queries/02_sales/sales_queries.sql`](../../sql/queries/02_sales/sales_queries.sql).

---

## SALES-01: Sub-categories with a negative profit margin

**Business Question:** Which sub-categories are actively losing
money, not just underperforming relative to others?

**SQL:** *(see source file — `GROUP BY` + `HAVING SUM(profit) < 0`)*

**Explanation:** `HAVING` filters on an *aggregated* value
(`SUM(profit)`), which is why it can't be a `WHERE` clause — `WHERE`
filters rows before aggregation happens, `HAVING` filters groups after.

**Output:**
| category | sub_category | revenue | profit | profit_margin_pct |
|---|---|---|---|---|
| Furniture | Tables | $757,042.17 | **−$64,083.55** | **−8.46%** |

**Business Insight:** Confirms EXEC-05's finding with precision:
**Tables is the only sub-category in the entire business that loses
money outright**, at a company-wide scale — not a handful of bad
orders. This deserves a direct pricing/discounting review, which
SALES-02 explains the likely cause of.

---

## SALES-02: Discount level vs. profit margin

**Business Question:** Are steeper discounts actually correlated with
lower profitability, and by how much?

**SQL:** *(see source file — `CASE` bucketing a continuous variable
into discount bands)*

**Explanation:** `CASE` is used here to turn a continuous number
(`discount`, 0 to 1) into meaningful business categories. This is one
of the most common real-world uses of `CASE` — raw continuous values
are rarely what a stakeholder wants to see; buckets are.

**Output:**
| discount_bracket | line_items | revenue | profit | profit_margin_pct |
|---|---|---|---|---|
| No Discount | 29,009 | $6,992,410.95 | $1,770,695.55 | **25.32%** |
| 1–10% | 4,679 | $1,962,620.58 | $338,190.23 | 17.23% |
| 11–20% | 6,274 | $1,757,261.77 | $173,256.04 | 9.86% |
| 21–30% | 967 | $382,555.19 | −$21,155.62 | −5.53% |
| **30%+** | 10,361 | $1,547,658.76 | **−$793,529.65** | **−51.27%** |

**Business Insight:** This is the single most actionable finding in
the entire sales analysis. Profit margin declines **monotonically**
as discount increases, crossing into loss territory above 20%
discount, and **10,361 line items (over 20% of all orders) were sold
at 30%+ discount, losing money at a −51.27% margin.** This single
discount bracket alone accounts for a $793,530 loss — more than half
of total company profit ($1.47M) is being offset by this one
practice. This directly explains the Tables sub-category's loss
(SALES-01) and is a clear candidate for a discounting policy cap.

---

## SALES-03: Sales and profitability by shipping mode

**Business Question:** Does how we ship orders relate to
profitability — is faster shipping eating margin via shipping cost?

**SQL:** *(see source file)*

**Output:**
| ship_mode | revenue | shipping_cost_pct_of_revenue |
|---|---|---|
| Standard Class | $7,578,655.51 | 8.11% |
| Second Class | $2,565,672.42 | 12.24% |
| First Class | $1,830,977.00 | 16.83% |
| **Same Day** | $667,202.32 | **17.38%** |

**Business Insight:** Shipping cost as a percentage of revenue rises
steadily with shipping speed — **Same Day shipping costs more than
double Standard Class as a share of revenue.** This is expected
directionally, but the magnitude (17.38% of revenue consumed by
shipping alone on Same Day orders) is worth a controlled experiment:
does GlobalMart currently price Same Day shipping to customers in a
way that recovers this cost, or is speed being subsidized silently?

---

## SALES-04: Order priority vs. profit margin

**Business Question:** Do "Critical" priority orders behave
differently (e.g., discounted more, less profitable) than "Low"
priority ones?

**SQL:** *(see source file — `CASE` used inside `ORDER BY` for custom
sort order, not just value bucketing)*

**Explanation:** The `ORDER BY CASE order_priority WHEN 'Critical'
THEN 1 ...` pattern sorts categorical values into a business-meaningful
order (Critical → High → Medium → Low) instead of PostgreSQL's default
alphabetical sort, which would show "Critical, High, Low, Medium" — a
confusing order for a stakeholder to read.

**Output:**
| order_priority | order_count | avg_discount | profit_margin_pct |
|---|---|---|---|
| Critical | 1,967 | 0.137 | 12.60% |
| High | 7,767 | 0.143 | 11.04% |
| Medium | 14,484 | 0.144 | 11.87% |
| Low | 1,212 | 0.142 | 10.33% |

**Business Insight:** Order priority has **surprisingly little effect
on discount or margin** — all four tiers sit within a tight 10.3–12.6%
margin band, and average discount is nearly identical across all
priorities (~14%). This is actually a useful negative result: order
priority is an operational/fulfillment signal, not a profitability
signal — leadership shouldn't expect priority-based interventions to
move the profit needle.

---

## SALES-05: Top 10 products by total profit

**Business Question:** Which individual products should we actively
promote or prioritize restocking, as our biggest profit drivers?

**SQL:** *(see source file — `RANK()` over a product-aggregated CTE)*

**Output (top 5 of 10):**
| profit_rank | product_name | category | total_profit |
|---|---|---|---|
| 1 | Canon imageCLASS 2200 Advanced Copier | Technology | $25,199.94 |
| 2 | Cisco Smart Phone, Full Size | Technology | $17,238.52 |
| 3 | Motorola Smart Phone, Full Size | Technology | $17,027.14 |
| 4 | Hoover Stove, Red | Office Supplies | $11,807.96 |
| 5 | Sauder Classic Bookcase, Traditional | Furniture | $10,672.06 |

**Business Insight:** **7 of the top 10 profit-driving products are
Technology** (phones, copiers, routers) — consistent with Technology's
category-level margin lead from EXEC-03. These are strong candidates
for featured placement, bundling, or inventory prioritization.

---

## SALES-06: Loss-making products despite above-average sales volume

**Business Question:** Are there "hidden" problem products — ones
that look successful by revenue but are actually losing money?

**SQL:** *(see source file — subquery for the company-wide average
sales per product, used as a filter threshold)*

**Explanation:** `WHERE total_sales > (SELECT AVG(total_sales) FROM
product_summary)` is a scalar subquery used as a dynamic threshold —
this is more maintainable than hardcoding a number, since it
automatically adjusts if the underlying data changes.

**Output (top 5 of 10):**
| product_name | category | total_sales | total_profit |
|---|---|---|---|
| Cubify CubeX 3D Printer Double Head Print | Technology | $11,099.96 | **−$8,879.97** |
| Lexmark MX611dhe Monochrome Laser Printer | Technology | $16,829.90 | −$4,589.97 |
| Motorola Smart Phone, Cordless | Technology | $38,931.04 | −$4,447.04 |
| Cubify CubeX 3D Printer Triple Head Print | Technology | $7,999.98 | −$3,839.99 |
| Bevis Round Table, Adjustable Height | Furniture | $5,654.80 | −$3,649.90 |

**Business Insight:** Notably, even Technology — the strongest
category overall — has genuine problem products. The **Cubify CubeX
3D Printer** loses nearly 80% of its own sales value in profit
(−$8,880 profit on $11,100 revenue) — this isn't a discounting story
like Tables; a product this unprofitable relative to its own sales
volume is worth investigating for cost-of-goods or pricing issues
specifically, independent of the discount policy question raised in
SALES-02.
