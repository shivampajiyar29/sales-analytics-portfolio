# Screenshots Needed

The README references these 9 screenshots by exact filename — once
the `.pbix` is built following `docs/powerbi/`'s specifications,
capture each one and save it to this folder with the filename shown.
No further README edits needed; the images will simply appear.

| # | Filename | What to Capture | Source Spec |
|---|---|---|---|
| 1 | `01_dashboard_home.png` | Page 1 (Executive Summary), unfiltered, full page | `docs/powerbi/pages/page1_executive_summary.md` |
| 2 | `02_data_model.png` | Model view (Modeling tab -> Model view) showing all 5 tables and their relationships | `docs/powerbi/data_model_relationships.md` |
| 3 | `03_power_query.png` | Power Query Editor showing the `orders` query's Applied Steps, including the `discount_bracket` calculated column | `powerbi/power_query/orders.pq` |
| 4 | `04_kpi_cards.png` | Close-up of the 4 KPI cards on Page 1 | `docs/powerbi/pages/page1_executive_summary.md`, Section 2 |
| 5 | `05_scatter_plot.png` | The Customer Revenue vs. Margin scatter plot on Page 5, ideally with Sean Miller or Becky Martin's tooltip visible | `docs/powerbi/pages/page5_customer_analysis.md`, Section 2 |
| 6 | `06_forecast_page.png` | Page 6 (Forecasting), hero chart showing the forecast projection and confidence band | `docs/powerbi/pages/page6_forecasting.md` |
| 7 | `07_mobile_layout.png` | Power BI's Mobile Layout view (View tab -> Mobile Layout) for Page 1 | `docs/powerbi/wireframes/page1_executive_summary_mobile.svg` |
| 8 | `08_drill_through.png` | Mid-drill-through -- right-click context menu visible on the Page 1 sub-category bar chart, showing the "Drill through -> Product Analysis" option | `docs/powerbi/page1_interactions.md` |
| 9 | `09_tooltip_example.png` | The custom tooltip page in action, hovering a bar in Page 1's sub-category chart | `docs/powerbi/pages/page1_executive_summary.md`, Section 6 |

## Capture Guidelines

- Use Power BI Desktop's actual rendering, not a mockup — these
  should be real screenshots of the built `.pbix`, not the SVG
  wireframes (which already exist in `docs/powerbi/wireframes/` and
  serve a different purpose: planning, not final evidence).
- PNG format, reasonably sized (aim for under 500KB each -- resize if
  Power BI's export is larger) so the repository stays lightweight.
- Crop tightly to the relevant visual/panel rather than capturing the
  entire screen with taskbar/browser chrome visible.

## Once Captured

Run `git add docs/screenshots/*.png && git commit -m "docs: add dashboard screenshots"`
— no other changes needed, since the README already references these
exact paths.
