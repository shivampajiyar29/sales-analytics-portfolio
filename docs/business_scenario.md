# Business Scenario — GlobalMart Retail Analytics

> This document frames the entire project. Every KPI, query, and dashboard
> page traces back to a real business question a stakeholder would ask.
> Use this as your "elevator pitch" context in interviews.

## The Company

**GlobalMart** is a fictional mid-size retail company operating across
multiple product categories (Furniture, Office Supplies, Technology) and
selling to customers across several global regions and market segments
(Consumer, Corporate, Home Office).

## The Business Problem

GlobalMart's leadership team currently reviews performance through
scattered spreadsheets with no single source of truth. Regional managers,
the sales team, and the executive team each ask different questions but
have no consistent way to answer them. Leadership has asked the Analytics
team (you) to:

1. Consolidate raw sales data into a governed, queryable database.
2. Answer recurring business questions with reliable SQL logic instead
   of ad-hoc spreadsheet formulas.
3. Build a self-service Power BI dashboard so stakeholders can explore
   data themselves instead of requesting one-off reports.

## Stakeholders & Their Questions

| Stakeholder | Core Questions |
|---|---|
| **CEO / Executive Team** | Are we growing? What's our profit margin trend? Which regions/segments drive the business? |
| **VP of Sales** | Which products and categories are underperforming? Where are we losing money on discounts? |
| **Regional Sales Managers** | How is my region doing vs. others? Who are my top customers? |
| **Marketing / Customer Team** | Who are our most valuable customers (CLV)? What's our repeat purchase rate? |
| **Operations / Logistics** | Which shipping modes are we relying on, and how does shipping cost eat into margins on lower-priced orders? |
| **Finance** | What is Average Order Value? What is Year-over-Year growth by quarter? |

## Success Criteria (what this project needs to prove)

- A cleaned, validated, analysis-ready dataset with documented data quality rules.
- A normalized relational schema that could support real transactional growth.
- SQL query logic that answers each stakeholder question above, written
  the way a data team would maintain it (readable, commented, reusable).
- A KPI framework with clear, defensible business definitions (no
  ambiguous "revenue" — every metric has an explicit formula).
- A Power BI dashboard usable by non-technical stakeholders, with
  drill-through and filtering so each persona above can self-serve.

## Why this framing matters in an interview

Recruiters and hiring managers see a lot of "I cleaned a CSV and made a
chart" portfolio projects. Framing the same technical work around a
named company and named stakeholders demonstrates you understand *why*
analytics work exists — to answer business questions and support
decisions, not just to produce artifacts. When asked "walk me through a
project," you can say: "GlobalMart's leadership had no single source of
truth for sales performance, so I built..." — that's a story, not a
tool list.
