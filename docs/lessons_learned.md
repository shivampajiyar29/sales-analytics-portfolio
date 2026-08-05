# Lessons Learned

Genuine reflections from building this project, organized around the
real bugs and decisions that happened along the way — not generic
"I learned SQL" statements, but the specific, sometimes uncomfortable
moments where an assumption turned out to be wrong.

## 1. Profiling before cleaning catches bugs cleaning-first would miss

The very first real bug in this project was a date format assumption
— `MM/DD/YYYY` instead of the actual `DD-MM-YYYY` — caught only
because profiling (Step 2) ran *before* any cleaning logic was
written, and reported 102,580 unparseable date values instead of
silently producing garbage. If I'd written the cleaning script first
and eyeballed a few rows, this almost certainly would have shipped
silently. **Lesson: evidence-gathering has to come before
transformation, not be treated as an optional first draft of it.**

## 2. "It ran without an error" is not the same as "it's correct"

The ETL pipeline's first full run (Step 5) technically succeeded —
no exceptions, no crashes — but its own validation gate caught 811
orders with unresolved foreign keys. The root cause (Postgres's
`COPY FORMAT text` not understanding CSV-style quote-escaping,
corrupting a product name containing a literal `"` character) would
never have surfaced from a syntax check alone. **Lesson: a validation
gate that checks the actual data, not just the exit code, is what
catches the bugs that matter.**

## 3. Normalization decisions should be tested against real data, not assumed

I almost designed the Products table with `product_id` as the primary
key — the obvious, "clean" choice. Testing that assumption against
the actual data first revealed `product_id` is reused across 457
genuinely different products (8.56% of rows). Designing the schema
*before* checking this would have produced a technically-working but
quietly-wrong database — every product-level query would have
silently merged unrelated products. **Lesson: "looks like a key"
and "is a key" are different claims, and only one of them is
checkable.**

## 4. The most valuable finding wasn't the most technically complex one

The single highest-impact discovery in the entire project — discounts
above 20% run a -51.27% margin, costing an estimated $793K/year — came
from a straightforward `CASE`-based bucketing query, not a window
function or a subquery. Meanwhile, some of the more sophisticated SQL
(nested window aggregates, `PERCENT_RANK()`) supported real but
smaller findings. **Lesson: technical sophistication and business
impact are not the same axis, and it's worth resisting the pull to
over-engineer a query just because a simpler one feels
"unimpressive."**

## 5. Saying "no" to a requested feature is sometimes the stronger answer

When asked to synthesize Returns data (with full disclosure) to
satisfy an original "5-table schema" goal, the better answer — after
review — was removing Returns from scope entirely rather than
generating even clearly-labeled synthetic data. **Lesson: disclosure
is good practice, but "don't fabricate what doesn't exist" is a
stronger and simpler principle than "fabricate carefully."**

## 6. A dashboard's job is to make a decision easier, not to display every query

Roughly 40% of originally-planned dashboard visuals were cut across
Pages 2-7, each with a documented reason
(`[Duplicate insight]`, `[Low actionability]`, `[Tool limitation]`).
The instinct to include every validated SQL query as a dashboard
visual — "I did the analysis, so it should be shown" — actively
worked against the dashboard's actual job. **Lesson: a finding
being true and validated doesn't automatically mean it earns a
visual; it has to also change what someone does next.**

## 7. Reusing a semantic model is a design outcome, not an accident

Pages 4, 5, and 7 of the Power BI dashboard needed **zero new DAX
measures** — every visual on those pages reused the 12-measure
library built once in Step 8. That didn't happen by luck; it happened
because the KPI dictionary (Step 7) forced every metric's exact
formula to be defined once, before any dashboard page existed to
consume it. **Lesson: the discipline of defining a metric precisely,
once, before building anything on top of it, pays compounding
dividends later — three tools (SQL, Python, DAX) all agreeing on
"Total Revenue" isn't a coincidence, it's what happens when the
definition was nailed down first.**

## 8. Environment constraints are worth stating plainly, not working around invisibly

Power BI Desktop can't run in this project's Linux development
environment. Rather than pretend otherwise or quietly skip that part
of the work, the honest response was: build the complete
specification (DAX, Power Query M, wireframes, validation checklists)
and hand off the actual `.pbix` assembly explicitly. **Lesson: a
clearly-stated limitation, with a concrete plan around it, is more
credible -- and more useful to whoever reads it next -- than an
implied claim of having done something that wasn't actually possible
to do.**
