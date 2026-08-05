# Interview Talking Points — 5-Minute Walkthrough

A spoken narrative script, not just bullet notes — read it out loud
once or twice before an interview so it comes out naturally rather
than sounding recited. Roughly 5 minutes at a normal speaking pace.
Timestamps are approximate guides, not a strict script to memorize
word-for-word.

---

### The Business Problem (30 seconds)

> "I built this as if I were the first analyst hired at a mid-size
> retailer — GlobalMart — that had no single source of truth for
> sales performance. Leadership, sales, regional managers, and
> marketing each had their own spreadsheets, and nobody could agree
> on basic numbers like revenue or margin. So the project's actual
> goal wasn't 'build a dashboard' — it was 'give this company one
> trustworthy set of numbers that three different tools all agree
> on, and turn that into decisions leadership can act on.'"

### The Architecture (60 seconds)

> "It's a five-layer pipeline: raw CSV data goes through a Python
> cleaning and validation stage — using Pandera for schema
> validation, not just eyeballing it — then loads into a normalized
> PostgreSQL star schema through an ETL pipeline that's fully
> transactional, so a bad load never leaves the database
> half-updated. From there, I built two parallel analysis layers:
> 30 SQL queries organized by business stakeholder, and a Python
> layer that independently re-derives every KPI. Finally, Power BI
> sits on top, with a 12-measure DAX library and a 7-page dashboard.
> The important design decision is that SQL, Python, and DAX all
> compute the same numbers *independently* — that's not
> redundancy, that's how you prove the whole pipeline is actually
> correct."

### A Key Technical Decision (60 seconds — pick ONE to go deep on, don't try to cover several)

> "One decision I'd highlight: when I was designing the database
> schema, my first instinct was to use `product_id` as the primary
> key for the Products table — the obvious choice. But before
> committing to that, I tested it against the real data, and found
> `product_id` is actually reused across 457 genuinely different
> products — about 8.5% of all order rows. Using it as a primary key
> would have silently merged unrelated products together. So I used
> a surrogate key instead, with a uniqueness constraint on the real
> combination that mattered. The broader point is: I don't design a
> schema from a column list, I test whether the data actually behaves
> the way the design assumes it will."

### Validation Strategy (45 seconds)

> "Every KPI in this project is cross-validated three ways — the SQL
> query, an independent Python/Pandas calculation, and eventually the
> DAX measure in Power BI — and I have a document,
> `validation_report.md`, showing all three agreeing to the cent.
> When they *didn't* agree on the first try — during the ETL load, a
> product name with a literal quote character in it got corrupted by
> a formatting mismatch — my own validation gate caught it before
> anything got committed to the database. That's the real test of a
> validation strategy: not that it exists, but that it actually
> caught something."

### The Business Insights (60 seconds)

> "The single highest-impact finding: orders discounted above 20%
> run a negative profit margin — down to about −51% at the highest
> discount tier — and that one segment alone accounts for an
> estimated $793,000 in lost profit in the most recent year, which is
> more than half of total company profit. A second finding I like
> because it's counterintuitive: two of the top-20 customers by
> lifetime revenue are actually losing the company money once you
> look at margin instead of revenue — so a naive 'reward our biggest
> spenders' loyalty program would be rewarding the wrong people.
> Both of those became specific, numbered recommendations with
> estimated dollar impact, not just observations."

### What I'd Improve Next (30 seconds)

> "Two things. First, the discount-cap recommendation is based on
> historical correlation, not a controlled experiment — the honest
> next step before rolling it out company-wide would be an A/B test
> to confirm capping future discounts actually recovers margin rather
> than just reducing order volume. Second, I deliberately left
> Returns data out of this project entirely, rather than simulate
> it, because no real reliable Returns data existed for the sourced
> dataset — I'd rather say 'this is out of scope' clearly than
> fabricate something that looks real."

---

## Anticipated Follow-Up Questions

**"Why PostgreSQL instead of just doing everything in Pandas?"**
> A real business needs one governed source of truth multiple tools
> can query consistently — SQL, Python, and Power BI all reading from
> the same database is what makes the cross-validation meaningful. If
> everything lived only in a Python script's memory, there'd be
> nothing independent to check it against.

**"How would this change at 10x the data volume?"**
> I actually measured this — `docs/python_performance_report.md`
> shows database I/O, not computation, is already the bottleneck at
> this scale (56% of total runtime). At 10x volume I'd expect that
> gap to widen further, so the first optimization wouldn't be
> rewriting any KPI formula, it'd be reducing round-trips — batching
> reads, or moving some aggregation into the database itself instead
> of pulling raw rows into Pandas.

**"What was the hardest bug you ran into?"**
> The product name / quote-escaping bug during the ETL load — it's
> the kind of bug that's easy to miss because it doesn't crash
> anything, it just quietly corrupts 148 values. Finding it required
> trusting the validation gate's output over my assumption that "the
> load succeeded" meant "the load was correct."
