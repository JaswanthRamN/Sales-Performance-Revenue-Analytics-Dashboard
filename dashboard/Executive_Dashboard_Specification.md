# Power BI Executive Dashboard Specification

## 1. Dashboard objective

The Executive Overview page should answer four questions in under ten seconds:

1. How much net revenue and profit did the business generate?
2. Is performance improving versus the comparable prior period?
3. Which channels, regions, and product categories are driving the result?
4. Where is revenue being lost through discounts and refunds?

The default view uses **2025 YTD through June 30, 2025**, compared with **January-June 2024**. All regions, channels, and product categories are selected by default.

## 2. Recommended canvas and grid

- Power BI page size: **Custom 1440 x 810 (16:9)**.
- Grid: **12 columns**, 24 px outside margin, 16 px gaps.
- Reading order: left-to-right, then top-to-bottom.
- Keep every key visual visible without scrolling.
- Use one dominant trend visual and no more than five supporting visuals.

### Page wireframe

```text
+--------------------------------------------------------------------------------------+
| Sales Performance | Executive Overview                         Data through 30 Jun 25 |
+--------------------------------------------------------------------------------------+
| Overview | Revenue & Margin | Products | Customers | Regions | Sales Team | Returns  |
+--------------------------------------------------------------------------------------+
| Date: 2025 YTD | Compare: Prior Year | Region: All | Channel: All | Reset filters     |
+--------------------------------------------------------------------------------------+
| Net Revenue | Gross Profit | Gross Margin | Revenue Orders | Average Order Value     |
+------------------------------------------------------+-------------------------------+
|                                                      |                               |
| Net Revenue Trend: current period vs prior year      | Revenue by Channel            |
|                                                      |                               |
+-----------------------------+------------------------+-------------------------------+
| Revenue by Region           | Gross Profit by        | Gross-to-Net Revenue Bridge   |
| ranked bar                  | Product Category       |                               |
+-----------------------------+------------------------+-------------------------------+
```

## 3. KPI cards

Use five cards in one row. Each card contains a short label, current value, comparison delta, comparison label, and an information tooltip with the metric definition. Do not add decorative icons.

| KPI card | 2025 YTD example | Comparison | Why it belongs |
|---|---:|---:|---|
| Net Revenue | **$8.61M** | **+1.7% YoY** | Primary top-line outcome after discounts and processed refunds. It should be the first and visually strongest card. |
| Gross Profit after adjustments | **$3.79M** | **+3.4% YoY** | Revenue alone can hide low-value growth; profit shows the economic contribution. |
| Gross Margin | **44.0%** | **+0.7 pp YoY** | Shows whether growth quality is improving. Use percentage-point change, not percentage change. |
| Revenue Orders | **7,652** | **+0.7% YoY** | Explains whether revenue movement is driven by transaction volume. |
| Average Order Value | **$1,186.84** | **+0.5% YoY** | Separates ticket-size improvement from order-count growth. |

Card formatting:

- Use a neutral white surface with a 1 px gray border.
- Use the primary blue accent only on the Net Revenue card.
- Positive and negative deltas must include an arrow and text, not color alone.
- Abbreviate card values (`$8.61M`) and show exact values in tooltips.
- Show `BLANK` as an em dash; never show infinity or a misleading zero.

Optional card for the Returns page, not the executive row: **Refund impact / Gross Revenue**. CAC, CLV, channel ROI, and revenue versus budget should not appear until marketing-spend, customer-value, and target tables are available.

## 4. Recommended charts and rationale

### 4.1 Net Revenue Trend - line chart

**Placement:** Middle row, columns 1-8. This is the dominant visual.

**Fields**

- X-axis: `Date[Month Year]`, sorted by `Date[Month Start]`.
- Y-axis: `[Net Revenue]`.
- Comparison series: `[Net Revenue PY]`.
- Tooltip: Net Revenue, YoY %, Gross Profit, Orders, AOV.

**Why selected:** A line chart makes direction, seasonality, peaks, and declines easy to see. The prior-year line provides context on the same scale without the distortion of a secondary axis. For the current default period, June 2025 is visibly weaker than January and March, which deserves executive attention.

**Formatting:** Current period uses primary blue with markers; prior period uses medium gray. Directly label the final point of each line and keep gridlines light.

### 4.2 Revenue by Channel - horizontal bar chart

**Placement:** Middle row, columns 9-12.

**Fields**

- Y-axis: `orders[channel]`.
- X-axis: `[Revenue Before Refunds]` or a correctly allocated channel-level net revenue measure.
- Data labels: value and share of total.
- Tooltip: Orders, AOV, Gross Margin, YoY %.

**Why selected:** A ranked bar chart supports exact comparison better than a pie or donut. It immediately shows Online as the largest channel while preserving the relative scale of In-Store and Marketplace.

**Interaction:** Selecting a channel cross-filters every other page visual. Keep channel colors stable across all report pages.

### 4.3 Revenue by Region - ranked horizontal bar chart

**Placement:** Bottom row, columns 1-4.

**Fields**

- Y-axis: `customers[region]`, sorted descending by `[Gross Revenue]`.
- X-axis: `[Gross Revenue]`.
- Tooltip: Net Revenue, Orders, Customers, AOV, YoY %.

**Why selected:** Executives need precise regional ranking. Bars are easier to compare than geographic areas and avoid the misleading effect of differently sized map regions. Use a filled or bubble map only on the dedicated Regions page, where spatial exploration is the main task.

### 4.4 Gross Profit by Product Category - horizontal bar chart

**Placement:** Bottom row, columns 5-8.

**Fields**

- Y-axis: `products[category]`, sorted descending by `[Gross Profit after adjustments]`.
- X-axis: `[Gross Profit after adjustments]`.
- Tooltip: Revenue, Units, Gross Margin %, Revenue Share %.

**Why selected:** Ranking by profit, instead of revenue, directs attention to economic value. The margin tooltip reveals categories with high revenue but weaker profitability without adding another axis.

**Formatting:** Show the top five categories and group the remainder as `Other` only when category count grows beyond ten. For the current seven categories, display all seven.

### 4.5 Gross-to-Net Revenue Bridge - waterfall chart

**Placement:** Bottom row, columns 9-12.

**Steps:** Gross Revenue -> Order Discounts -> Processed Refunds -> Net Revenue.

**Why selected:** A waterfall reconciles the headline KPI and makes revenue leakage explicit. It is more informative than a single refund-rate card because executives can see both deduction components and their dollar impact.

**Formatting:** Gross and Net totals use navy/teal. Discounts and refunds use amber/red. Label every bar because there are only four steps.

## 5. Slicers

Keep the visible slicer strip compact. Slicers are intended for frequent consumer interaction.

| Slicer | Control | Scope | Recommendation |
|---|---|---|---|
| Date | Between/relative date with preset bookmark buttons | Synced across all pages | Default to 2025 YTD. Provide MTD, QTD, YTD, and Custom bookmarks. |
| Compare to | Horizontal button slicer | All comparison measures | Prior year, prior period, and target. Hide Target until a target fact table exists. |
| Region | Dropdown with search and Select all | Synced across pages | Uses customer region on executive/customer pages; clearly label geographic basis. |
| Channel | Horizontal segmented button or dropdown | Synced across pages | Online, In-Store, Marketplace. Use the same order everywhere. |

Secondary slicers belong in a collapsible filter panel opened by a **More filters** button:

- Product Category
- Customer Segment
- State
- Sales Team / Sales Representative
- Order Status, limited to operational pages

Add a visible **Reset filters** button tied to the default-state bookmark. Show active-filter count next to More filters.

## 6. Filters

Filters are developer-controlled guardrails rather than primary interaction controls.

- **Report-level filter:** Exclude test or invalid records when a data-quality flag is available.
- **Page-level revenue filter:** Revenue measures count only `Completed` and `Shipped` orders.
- **Visual-level filters:** Top N only where explicitly stated; avoid silently hiding categories.
- Hide the standard Filters pane for executive consumers after testing. Keep it available to report editors.
- Use `Edit interactions` so the comparison selector changes measures but is not affected by chart selections.
- Configure drill-through filters for Region, Product Category, Customer, and Sales Representative.

## 7. Navigation

Use a top horizontal **Page Navigator** under the header:

1. Executive Overview
2. Revenue & Margin
3. Products
4. Customers
5. Regions
6. Sales Team
7. Returns

Navigation behavior:

- Highlight the active page with a filled navy tab and white text.
- Use text labels; icons alone are not sufficiently clear.
- Add Back buttons on drill-through pages.
- Add Reset filters and an information button at the right side of the slicer strip.
- Use report-page tooltips for metric definitions and a hidden Help page for KPI logic and data freshness.
- Create a phone layout with KPI cards, trend, channel, and one ranked driver chart in that order.

## 8. Color theme

Use the included `executive-theme.json` file.

| Role | Hex | Use |
|---|---|---|
| Header navy | `#12304A` | Header, selected navigation, final totals |
| Primary blue | `#2F6BFF` | Current-period revenue and primary selections |
| Teal | `#0F8B8D` | Profit, positive totals, In-Store channel |
| Amber | `#F59E0B` | Marketplace and warning states |
| Red | `#D64550` | Refund deductions and negative exceptions |
| Canvas | `#F5F7FA` | Report page background |
| Surface | `#FFFFFF` | KPI cards only |
| Main text | `#172033` | Titles and values |
| Secondary text | `#667085` | Context labels and prior-period annotations |
| Border/grid | `#DDE3EA` | Card borders and chart gridlines |

Accessibility rules:

- Maintain at least 4.5:1 contrast for normal text.
- Pair red/green with arrows, signs, or status words.
- Use the Selection pane to set a logical tab order.
- Add alt text to every visual and meaningful button labels.

## 9. Recommended supporting report pages

| Page | Primary visuals |
|---|---|
| Revenue & Margin | Monthly revenue/profit trend, gross-to-net waterfall, margin by channel, monthly matrix |
| Products | Category-to-SKU drill hierarchy, profit-ranked bar, revenue-versus-margin scatter, top/bottom product table |
| Customers | New vs returning revenue, segment bars, RFM segment matrix, cohort retention heatmap |
| Regions | Filled/bubble map, region/state ranking, YoY growth bars, store detail drill-through |
| Sales Team | Quota attainment bullet chart, rep ranking, revenue trend, team/rep drill-through |
| Returns | Refund trend, refund rate, reason-code bars, category/channel contribution, return-detail table |

Avoid gauges, 3D charts, pie charts with many categories, word clouds, and dual-axis charts. They consume space or make comparison less reliable.

## 10. Power BI implementation notes

1. Build a proper Date dimension and mark it as the model's date table.
2. Use a star schema: dimensions filter facts in one direction. Avoid many-to-many relationships unless justified.
3. Add an inactive Date-to-Returns relationship on `returns[return_date]`; the refund measure should activate it and suppress the active order-date relationship while calculating refund activity.
4. Create measures instead of calculated columns for KPIs. Use the definitions in `Executive_Dashboard_Measures.dax`.
5. Use field parameters only on detail pages. The executive page should have stable visual meaning.
6. Apply consistent display folders: `Revenue`, `Profitability`, `Orders`, `Customers`, and `Time Intelligence`.
7. Use Import mode for the current SQLite-sized dataset. Configure incremental refresh only after moving to a supported production source.
8. Validate every KPI against the SQL source before publishing.

## 11. Current-data validation snapshot

The example figures in this specification were calculated read-only from `data/sales_analytics.db`:

- Data range: January 1, 2023 through June 30, 2025.
- 2025 YTD Net Revenue: $8,607,062.36.
- 2025 YTD Gross Profit after adjustments: $3,785,030.77.
- 2025 YTD Gross Margin: 43.98%.
- 2025 YTD Revenue Orders: 7,652.
- 2025 YTD Average Order Value: $1,186.84.

Before publication, resolve the difference between the comments and monthly logic in `sql/04_revenue_analysis.sql`: the monthly query currently describes processed refunds but does not subtract them. The Power BI definition should use one consistent Gross Revenue, Discounts, Refunds, and Net Revenue policy at every grain.

## 12. Acceptance checklist

- Default bookmark opens to 2025 YTD and prior-year comparison.
- All five KPI cards reconcile to validated source totals.
- Current and prior period always use equal-length date windows.
- Date, Region, and Channel slicers remain synchronized across pages.
- Chart selections cross-filter intentionally; no accidental interaction loops.
- Page loads within five seconds in Power BI Service under expected use.
- Tooltip definitions, alt text, keyboard order, and mobile layout are complete.
- No target, CAC, CLV, or ROI visual is published without its required source data.

