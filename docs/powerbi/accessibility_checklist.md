# Accessibility Checklist (Project-Wide)

Applies to all 7 dashboard pages, not just Page 1 — created now,
before Page 2, so every subsequent page is built against the same
standard from the start rather than retrofitted later.

## Measured Color Contrast Ratios (WCAG 2.1)

Computed directly (not estimated) for every text/background
combination actually used in this project's palette
(`docs/visualization_guidelines.md`). WCAG AA requires **4.5:1** for
normal text, **3:1** for large text (≥24px regular or ≥18.66px bold).

| Combination | Ratio | AA Normal Text | AA Large Text |
|---|---|---|---|
| Green text (`#2E7D32`) on white | 5.13:1 | Pass | Pass |
| Red text (`#C62828`) on white | 5.62:1 | Pass | Pass |
| White text on primary blue band (`#4C72B0`) | 4.84:1 | Pass | Pass |
| Primary blue text (`#4C72B0`) on white | 4.84:1 | Pass | Pass |
| **Primary blue text (`#4C72B0`) on KPI card bg (`#EDF1F8`)** | **4.27:1** | **Fail** | Pass |
| Green text (`#2E7D32`) on KPI card bg (`#EDF1F8`) | 4.53:1 | Pass (barely) | Pass |
| Gridlines (`#E0E0E0`) on white | 1.32:1 | N/A — decorative, not text | N/A |

### The One Real Finding: Blue Text on KPI Card Background

The `Total Revenue` and `Average Order Value` KPI cards (Page 1) use
`#4C72B0` blue text on the `#EDF1F8` card background — this measures
**4.27:1**, which fails WCAG AA for normal-size text (needs 4.5:1).
**This is currently compliant only because the KPI card value text is
large** (26px in the wireframe, comfortably above the 24px large-text
threshold, where the requirement drops to 3:1).

**Rule going forward:** this specific blue-on-card-background
combination must **never** be used for smaller text (e.g., if a
future page reuses this styling for a smaller secondary metric label)
without either (a) increasing font size to qualify as "large," or
(b) darkening the blue (a quick check: `#3D5C8C` or darker would
clear 4.5:1 at any size — to be confirmed with the same measurement
script before use, not assumed). This constraint is now documented so
it's a conscious choice on every future page, not an accident.

## Non-Color Encoding (beyond the red/green rule)

`visualization_guidelines.md` already requires a secondary cue
(position, sign, pattern) alongside any red/green performance
signaling, for the ~8% of men with red-green color blindness. Applied
concretely on Page 1: the sub-category bar chart's zero-line and
`+`/`−` sign in data labels serve as that secondary cue (see
`chart_discount_vs_margin()` in `eda_visualizations.py`, which
established this same pattern in Step 7 — carried forward
consistently into the Power BI visuals).

## Power BI-Specific Accessibility Mechanisms

| Mechanism | Requirement | Applies To |
|---|---|---|
| **Alt Text** | Every visual must have a meaningful Alt Text description set (Format pane -> General -> Alt Text) -- e.g. the sub-category bar chart's alt text should state the actual finding ("Bar chart showing profit margin by product sub-category; Tables is the only sub-category with negative margin at -8.46%"), not a generic label like "bar chart" | All visuals, all pages |
| **Tab Order** | Set a logical tab order (Format pane -> Tab Order) so screen-reader/keyboard users encounter visuals in the same top-to-bottom, left-to-right order a sighted user would follow, matching each page's documented wireframe layout | All pages |
| **Keyboard Navigation** | Confirm every slicer, drill-through action, and bookmark toggle is operable via Tab/Enter/Arrow keys alone, not mouse-only | All interactive elements |
| **"Show as a table" alternative** | Every visual supports Power BI's built-in "Show data table" (right-click a visual -> Show as a table) -- this is a free, built-in screen-reader-friendly alternative view and requires no extra configuration, but should be spot-checked per visual to confirm the underlying fields are meaningful when read as a plain table (e.g. a table showing raw `region_key` instead of `region` name would be meaningless -- reinforces `model_best_practices.md`'s rule about hiding surrogate keys) | All visuals |
| **Minimum font size** | No text anywhere in the report smaller than 9pt, per general accessibility guidance for on-screen dashboards | All pages |
| **Touch target size (mobile)** | Interactive elements (slicers, buttons) in the mobile layout must be at least 44x44px, per standard mobile accessibility guidance -- relevant specifically because Page 1's mobile wireframe already had to make deliberate space trade-offs (dropping the market donut) | Mobile layouts |

## Testing Checklist (repeat per page)

- [ ] Every visual has meaningful Alt Text (not blank, not generic)
- [ ] Tab order matches the visual left-to-right/top-to-bottom reading flow from that page's wireframe
- [ ] No text/background combination on the page falls below the measured thresholds above for its actual font size
- [ ] Every red/green signal has a non-color secondary cue
- [ ] "Show as a table" produces a meaningful (not surrogate-key-filled) view for every visual
- [ ] All interactions (slicers, drill-through, bookmarks) are keyboard-operable

## Why This Matters Beyond Compliance

Roughly 8% of men have some form of color vision deficiency, and
screen-reader users are entirely excluded by an unlabeled chart with
no Alt Text — for a dashboard whose entire purpose (per
`docs/business_scenario.md`) is letting stakeholders self-serve
instead of requesting reports from an analyst, an inaccessible
dashboard silently fails that goal for a meaningful fraction of its
actual audience. This isn't a checkbox exercise; it's the same
"who is this actually for" question the whole project has asked
since `docs/business_scenario.md` was written in Step 1.
