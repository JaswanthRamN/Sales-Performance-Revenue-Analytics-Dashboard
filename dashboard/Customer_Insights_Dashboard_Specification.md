# Power BI Customer Insights Dashboard Specification

## 1. Purpose

The Customer Insights report should help business leaders answer six questions:

1. Is the purchasing customer base growing?
2. Which customer segments create the most value?
3. Is growth coming from new or returning customers?
4. Who are the highest-value customers?
5. Are customers returning after acquisition?
6. Which customers and segments are most likely to churn?

Use two report pages instead of placing every visual on one crowded canvas:

- **Customer Overview** — growth, segmentation, new versus returning, and top customers.
- **Retention & Churn** — retention cohorts, repeat behavior, churn level, and churn drivers.

Both pages should use a custom **1440 x 810** canvas, a 12-column grid, 24 px outside margins, and 16 px visual gaps.

## 2. Available project data

### Core model

- `customers` — customer, original segment, region, registration date, and active flag.
- `orders` — order date, channel, customer, and order status.
- `order_items` — quantity and transaction value.

### Prepared customer analytics

- `rfm_segmentation.csv` — customer-level RFM scores and actionable RFM segment.
- `rfm_summary.csv` — current RFM segment totals and revenue contribution.
- `cohort_retention.csv` — acquisition cohort, months since acquisition, and retention percentage.
- `customer_churn.csv` — customer-level 90-day inactivity status as of June 30, 2025.
- `customer_frequency.csv` — lifetime order-frequency buckets.

The RFM, churn, and cohort files are point-in-time snapshots. Display their **as-of date** on visuals and regenerate them when the model refresh date changes.

## 3. Page 1 — Customer Overview

### Layout

```text
+--------------------------------------------------------------------------------------+
| Customer Insights | Customer Overview                         Data through 30 Jun 25 |
+--------------------------------------------------------------------------------------+
| Date | Region | Channel | Original Segment | RFM Segment | Reset filters             |
+--------------------------------------------------------------------------------------+
| Purchasing Customers | Customer Growth % | New Customers | Returning Customers       |
+------------------------------------------------------+-------------------------------+
|                                                      |                               |
| Customer Growth Trend                               | New vs Returning Customers    |
|                                                      |                               |
+-----------------------------------+--------------------------------------------------+
| Customers by RFM Segment          | Top Customers                                   |
+-----------------------------------+--------------------------------------------------+
```

### 3.1 KPI cards

Use the Power BI **New Card** visual for four headline metrics.

| KPI | Measure | Context label |
|---|---|---|
| Purchasing Customers | `[Purchasing Customers]` | Distinct customers with a completed or shipped order in the selected period |
| Customer Growth % | `[Customer Growth %]` | Versus the equivalent prior-year period |
| New Customers | `[New Customers]` | First qualifying purchase occurred in the selected period |
| Returning Customers | `[Returning Customers]` | Purchased in the period and first purchased before the period |

**Why cards:** These values establish customer scale, direction, acquisition, and loyalty before users inspect the diagnostic charts.

Formatting:

- Show whole-number customer counts with thousands separators.
- Show growth with one decimal place and an arrow plus `vs PY` label.
- Use green/teal for positive growth and red for negative growth, always paired with text.
- Use one emphasized card only: Customer Growth %.
- Put detailed definitions in report-page tooltips.

### 3.2 Customer Growth Trend — line chart

**Placement:** Columns 1-8 in the middle row.

**Fields**

- X-axis: `Date[Month Start]`, formatted `MMM yyyy`.
- Y-axis: `[Purchasing Customers]`.
- Comparison line: `[Purchasing Customers PY]`.
- Tooltip: Purchasing Customers, Customer Growth %, New Customers, Returning Customers, Customer Revenue.

**Why selected:** A line chart makes acceleration, deceleration, seasonality, and year-over-year gaps clear. Use one shared axis and avoid a secondary axis.

Formatting:

- Current period: primary blue, 3 px line, visible markers.
- Prior year: medium gray, 2 px line.
- Directly label the latest point when space permits.
- Use light horizontal gridlines and no chart border.

### 3.3 New vs Returning — stacked column chart

**Placement:** Columns 9-12 in the middle row.

**Fields**

- X-axis: `Date[Month Start]`.
- Y-axis: `[New Customers]` and `[Returning Customers]`.
- Tooltip: customer count, percentage of monthly customers, revenue, and AOV.

**Why selected:** Stacked columns show both total monthly customer activity and the acquisition-versus-loyalty mix. A donut would only show one period and hide changes over time.

Formatting:

- New Customers: amber.
- Returning Customers: teal.
- Keep the order and colors consistent in every report visual.
- Use a standard stacked chart for volume. Use 100% stacked columns only on a tooltip page when the question is specifically about mix.

### 3.4 Customer Segmentation — horizontal bar chart

**Placement:** Columns 1-5 in the bottom row.

**Fields**

- Y-axis: `rfm_segmentation[rfm_segment]`.
- X-axis: distinct customer count.
- Sort: descending by customer count.
- Tooltip: customers, percentage of customers, customer revenue, percentage of revenue, average recency, frequency, and monetary value.

**Why selected:** A ranked bar chart supports accurate comparison between RFM segments and remains readable with seven categories. It is more useful than a pie, donut, or treemap for comparing similar-sized segments.

Use stable segment colors only for important action groups:

- Champions and Loyal: teal/blue.
- Potential Loyal and New Customers: blue/amber.
- At Risk and Lost: amber/red.
- Needs Attention: neutral gray.

The current RFM snapshot contains 4,505 purchasing customers. Loyal customers are 26.5% of customers and 31.3% of revenue; Champions are 13.5% of customers and 22.7% of revenue. Keep these as validation baselines, not hard-coded labels.

### 3.5 Top Customers — matrix

**Placement:** Columns 6-12 in the bottom row.

**Columns**

- Customer Rank
- Customer Name
- Original Segment
- RFM Segment
- Region
- Customer Revenue
- Customer Orders
- Average Order Value
- Last Purchase Date
- Days Since Last Purchase

**Why selected:** Executives need exact customer names and values for account action. A matrix is more useful than a chart for this task and supports drill-through to a Customer Detail page.

Formatting:

- Apply a visual-level filter where `[Customer Rank] <= 10`.
- Add data bars to Customer Revenue only.
- Use conditional formatting for Days Since Last Purchase: neutral, amber, then red.
- Keep customer names left-aligned and numeric values right-aligned.
- Do not expose email or phone fields on an executive page.

## 4. Page 2 — Retention & Churn

### Layout

```text
+--------------------------------------------------------------------------------------+
| Customer Insights | Retention & Churn                         As of 30 Jun 2025       |
+--------------------------------------------------------------------------------------+
| Region | Original Segment | RFM Segment | Churn Status | Reset filters               |
+--------------------------------------------------------------------------------------+
| Retention Rate | Repeat Purchase Rate | 90-Day Churn Rate | Churned Customers        |
+--------------------------------------------------------------+-----------------------+
|                                                              |                       |
| Monthly Cohort Retention Heatmap                             | Churn by Segment      |
|                                                              |                       |
+--------------------------------------------------------------+-----------------------+
| At-Risk and Churned Customer Detail                                                   |
+--------------------------------------------------------------------------------------+
```

### 4.1 Retention KPI

Use a New Card with `[Retention Rate]` for equal-length current and previous periods.

**Why selected:** A card establishes the current loyalty outcome, while the cohort heatmap explains how retention develops after acquisition.

Always state the period basis in the subtitle. Do not mix period-to-period retention with the 90-day inactivity churn definition.

### 4.2 Repeat Purchase KPI

Use a New Card with `[Repeat Purchase Rate]`.

**Why selected:** Repeat purchase is easier to explain operationally than cohort retention and provides a complementary lifetime loyalty measure.

### 4.3 Cohort Retention — matrix heatmap

**Placement:** Columns 1-8 in the middle row.

**Fields**

- Rows: `cohort_retention[cohort_month]`.
- Columns: `cohort_retention[period]`.
- Values: maximum `retention_pct`, formatted as a percentage.
- Tooltip: cohort size, retained customers, months since first purchase, and retention percentage.

**Why selected:** A cohort heatmap shows where customers drop away and whether newer acquisition cohorts retain better than older cohorts. A single retention card cannot reveal these patterns.

Formatting:

- Rename `period` to `Months Since First Purchase` in the model.
- Use a single sequential scale from light blue to dark teal.
- Keep period 0 visible as the 100% baseline.
- Freeze row headers and use centered percentages.
- Do not use a red-green scale because retention is a continuous measure.

The current snapshot covers cohorts from January 2023 through January 2025. Weighted month-1 retention is approximately 26.2%; use this only as a source-validation baseline.

### 4.4 Churn by Segment — horizontal bar chart

**Placement:** Columns 9-12 in the middle row.

**Fields**

- Y-axis: Original Customer Segment or RFM Segment.
- X-axis: `[90-Day Churn Rate]`.
- Tooltip: total customers, churned customers, active customers, customer revenue, and average recency.

**Why selected:** Bars make segment differences precise and identify where retention activity should focus. Use a reference line only if the business has approved a churn threshold.

Formatting:

- Sort from highest to lowest churn rate.
- Use red for the churn measure and neutral gray for structure.
- Label every bar with the rate and churned-customer count.
- Avoid gauges; they show status but not the driver.

The current 90-day inactivity snapshot includes 4,506 purchasing customers: 1,869 churned and 2,637 active, producing a 41.48% churn rate. Display `As of June 30, 2025` beside this KPI.

### 4.5 At-Risk and Churned Customers — detail table

Display Customer, Segment, Region, RFM Segment, Revenue, Last Purchase Date, Days Since Last Purchase, Frequency, and Churn Status.

**Why selected:** The table turns the churn analysis into an actionable outreach list. Configure drill-through to a Customer Detail page and export permissions according to privacy policy.

Default sorting:

1. At Risk before Lost.
2. Highest customer revenue.
3. Longest days since purchase.

## 5. Slicers and interactions

### Synced slicers

- Date
- Region
- Sales Channel
- Original Customer Segment

### Page-specific slicers

- RFM Segment on both customer pages.
- Churn Status on Retention & Churn.
- Cohort Month for detailed cohort investigation.

Interaction rules:

- Selecting an RFM segment filters Top Customers and customer KPIs.
- Selecting New or Returning filters the Top Customers matrix when the business needs a customer list.
- Cohort heatmap selections should filter only cohort detail visuals, not the point-in-time churn snapshot.
- Snapshot visuals must show the refresh/as-of date because the Date slicer does not recalculate historical CSV snapshots.
- Add a Reset Filters bookmark and synchronize common slicers across report pages.

## 6. Metric definitions

Use one consistent order policy across all customer measures: only `Completed` and `Shipped` orders qualify as purchases unless a metric explicitly states otherwise.

- **Purchasing Customer:** Distinct nonblank customer with a qualifying order in the selected period.
- **New Customer:** Purchasing customer whose first qualifying order occurred within the selected period.
- **Returning Customer:** Purchasing customer whose first qualifying order occurred before the selected period.
- **Customer Growth %:** Current-period purchasing customers compared with the equivalent prior-year period.
- **Retention Rate:** Previous-period purchasing customers who purchased again in the current equal-length period divided by previous-period purchasing customers.
- **Period Churn Rate:** One minus period Retention Rate.
- **90-Day Churn:** Customer whose last non-cancelled purchase is more than 90 days before the snapshot date.
- **Repeat Purchase Rate:** Customers with at least two qualifying lifetime orders divided by customers with at least one qualifying lifetime order.
- **Top Customer Revenue:** Revenue before processed refunds, filtered to qualifying orders. If refunds can be reliably allocated to customers, replace this with customer-level Net Revenue.

The project SQL currently uses several different status policies (`Completed/Shipped`, `Completed/Shipped/Processing`, and `not Cancelled`). Standardize the policy before publishing so KPI totals reconcile across pages.

## 7. Data model recommendations

1. Reuse the marked `Date` table from `Executive_Dashboard_Measures.dax`.
2. Keep `customers` as the customer dimension with a one-to-many relationship to `orders`.
3. Keep `orders` one-to-many to `order_items`.
4. Relate `rfm_segmentation.csv` and `customer_churn.csv` one-to-one from the Customer dimension using `customer_id`. Merging their attributes into the Customer dimension in Power Query is also valid; update measure column references if you choose that approach.
5. Keep `cohort_retention.csv` as a separate aggregate table. Do not force a customer relationship because it contains cohort-period aggregates rather than customer rows.
6. Convert cohort month to a true date and period to a whole number.
7. Add the source refresh date as a column or a single-row refresh metadata table.
8. Use the measures in `Customer_Insights_Measures.dax` and place them in Customer, Retention, and Churn display folders.

## 8. Color and accessibility

Reuse `executive-theme.json`.

| Role | Color |
|---|---|
| Current customer activity | `#2F6BFF` |
| Returning/retained customers | `#0F8B8D` |
| New customers/warning | `#F59E0B` |
| Churn/lost customers | `#D64550` |
| Prior period | `#98A2B3` |
| Main text | `#172033` |
| Canvas | `#F5F7FA` |

- Pair status colors with text labels, arrows, or symbols.
- Maintain at least 4.5:1 contrast for normal text.
- Add alt text to every visual and set a logical keyboard tab order.
- Avoid 3D charts, decorative icons, word clouds, and multi-category pie charts.
- Use report-page tooltips for definitions rather than adding explanatory text inside charts.

## 9. Validation checklist

- New plus Returning equals Purchasing Customers for each displayed period.
- Customer counts exclude guest checkout rows with blank `customer_id`.
- Customer Growth uses an equivalent prior-year date window.
- RFM totals reconcile to `rfm_segmentation.csv`.
- Cohort cells reconcile to `cohort_retention.csv`.
- 90-day churn totals reconcile to `customer_churn.csv` and show the snapshot date.
- Top Customer revenue reconciles to qualifying order-item revenue.
- Date and snapshot-based visuals are clearly distinguished.
- All slicer interactions, drill-through, tooltips, mobile layout, and reset bookmarks are tested before publishing.
