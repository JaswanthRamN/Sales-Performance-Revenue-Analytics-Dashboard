# Power BI Product and Regional Performance Dashboard Specification

## 1. Purpose

These two detail pages extend the Executive Overview and answer different management questions:

- **Product Performance:** Which products and categories generate revenue, profit, volume, and margin, and which products need intervention?
- **Regional Performance:** Which regions and states generate revenue and profit, and where are growth or margin issues geographically concentrated?

Both pages should use the same Date table, revenue definitions, page navigation, theme, and filter state as the Executive Overview. Revenue-producing orders are limited to `Completed` and `Shipped` statuses.

## 2. Shared page standards

- Canvas: **1440 x 810**, 16:9.
- Outside margin: **24 px**; gaps: **16 px**; use an 8 px alignment grid.
- Reading order: header, navigation, slicers, KPIs, dominant visual, supporting visuals.
- Visible slicers: Date, Channel, and the two most relevant page dimensions.
- Put less-used slicers in a bookmark-driven **More filters** panel.
- Use report-page tooltips instead of adding duplicate labels or secondary charts.
- Use the existing `executive-theme.json` colors and typography.
- Sync Date, Region, Channel, and Product Category slicers across applicable pages.

## 3. Product Performance page

### 3.1 Questions answered

1. Which products contribute the most revenue, profit, and units?
2. Which categories are growing or declining?
3. Are high-revenue products also producing healthy margins?
4. Which active products have low sales, low margin, or excess stock?

### 3.2 Layout

```text
+--------------------------------------------------------------------------------------+
| Sales Performance | Product Performance                         Data through [date]  |
+--------------------------------------------------------------------------------------+
| Executive | Revenue | Products | Customers | Regions | Sales Team | Returns          |
+--------------------------------------------------------------------------------------+
| Date | Category | Brand | Channel | More filters | Reset filters                    |
+--------------------------------------------------------------------------------------+
| Product Revenue | Product Profit | Margin | Units Sold | Selling Products            |
+--------------------------------------------+-----------------------------------------+
|                                            |                                         |
| Top Products - selected metric             | Category Sales - current vs prior year  |
| ranked horizontal bar                      | clustered horizontal bar                |
|                                            +-----------------------------------------+
|                                            | Revenue vs Margin - product scatter     |
+--------------------------------------------+-----------------------------------------+
| Product detail matrix with conditional formatting and drill-through                 |
+--------------------------------------------------------------------------------------+
```

### 3.3 KPI cards

Use one modern multi-value Card visual with these measures:

| KPI | Format | Why selected |
|---|---:|---|
| Product Revenue | Currency, display units Auto | Establishes the page's top-line result in the current product context. |
| Gross Profit after adjustments | Currency | Prevents high-revenue, low-value products from appearing successful. |
| Gross Margin % | Percentage, 1 decimal | Shows the quality of product revenue. |
| Units Sold | Whole number | Separates volume performance from price effects. |
| Selling Products | Whole number | Shows the breadth of products producing revenue in the selected period. |

Use an information tooltip for each definition. Positive/negative comparisons must include signs or arrows, not color alone.

### 3.4 Top Products - ranked horizontal bar chart

**Visual:** Clustered horizontal bar chart.

**Fields**

- Y-axis: `products[product_name]`.
- X-axis: a field parameter containing `[Revenue Before Refunds]`, `[Gross Profit after adjustments]`, and `[Units Sold]`.
- Visual filter: `[Show Top N Product] = 1`.
- Tooltip: Product ID, Category, Brand, Revenue, Profit, Margin %, Units, Orders, Revenue Share %.
- Sort: selected metric descending.

**Controls:** Add a compact Top N slicer with 5, 10, 15, and 20. Default to 10.

**Why selected:** Product names are usually too long for a vertical chart. Horizontal bars preserve readable labels and make ranking and magnitude differences precise. A metric field parameter avoids three nearly identical charts while keeping the visual meaning explicit.

**Formatting**

- Use primary blue for all bars; highlight the selected product in navy.
- Show values at the end of bars.
- Do not use a rainbow color for individual products.
- Turn on the zoom slider only when Top N exceeds 15.

### 3.5 Category Sales - clustered horizontal bar chart

**Visual:** Clustered horizontal bar chart with current and prior-year revenue.

**Fields**

- Y-axis: `products[category]`.
- X-axis: `[Revenue Before Refunds]` and `[Revenue Before Refunds PY]`.
- Tooltip: Gross Profit, Gross Margin %, Units, Orders, Revenue Share %, YoY %.
- Sort: current revenue descending.

**Why selected:** Side-by-side bars support accurate current-versus-prior comparison across the seven categories. This is clearer than a pie chart and avoids the interpretive problems of a secondary axis.

**Formatting**

- Current period: primary blue.
- Prior year: medium gray.
- Keep all seven categories visible; do not apply Top N to the current dataset.
- Show YoY % in the tooltip and use conditional icons only in the supporting matrix.

### 3.6 Revenue versus Margin - scatter chart

**Visual:** Scatter chart.

**Fields**

- X-axis: `[Revenue Before Refunds]`.
- Y-axis: `[Gross Margin %]`.
- Size: `[Units Sold]`.
- Details: `products[product_name]`.
- Legend: `products[category]` only if category colors remain readable; otherwise omit the legend and use Category in the tooltip.
- Tooltip: Revenue, Profit, Margin, Units, Orders, Stock Quantity.

**Why selected:** The chart exposes high-revenue/low-margin and low-revenue/high-margin products that a ranking alone cannot reveal. Add constant lines for median revenue and target margin to create four actionable quadrants.

### 3.7 Product detail matrix

**Visual:** Matrix with drill hierarchy Category > Subcategory > Product.

**Values:** Revenue, Revenue Share %, Units, Orders, Gross Profit, Gross Margin %, Revenue YoY %, and Stock Quantity.

**Why selected:** A matrix supports detailed lookup, export, drill-down, and conditional formatting without crowding the ranking charts.

**Formatting**

- Data bars: Revenue and Profit.
- Icons with text/sign: YoY %.
- Red text plus warning icon: margin below 20%.
- Keep totals on and freeze the row header.
- Add drill-through to a hidden Product Detail page.

## 4. Regional Performance page

### 4.1 Geography definition

Use **customer geography** from `customers[region]`, `customers[state]`, and `customers[city]`. State clearly in the page subtitle that geography is based on the customer's address, not store location. Exclude guest orders without a linked customer from geographic visuals and disclose the excluded revenue in the tooltip or Help page.

### 4.2 Questions answered

1. Which regions generate the most revenue and profit?
2. Which regions combine scale with healthy margins?
3. Which states are growing, declining, or underperforming?
4. Where is performance geographically concentrated?

### 4.3 Layout

```text
+--------------------------------------------------------------------------------------+
| Sales Performance | Regional Performance                        Data through [date]  |
+--------------------------------------------------------------------------------------+
| Executive | Revenue | Products | Customers | Regions | Sales Team | Returns          |
+--------------------------------------------------------------------------------------+
| Date | Region | State | Channel | More filters | Reset filters                      |
+--------------------------------------------------------------------------------------+
| Regional Revenue | Regional Profit | Margin | Orders | Geographic Customers          |
+---------------------------------------------+----------------------------------------+
|                                             | Regional Revenue - ranked bar          |
| Azure Maps                                  +----------------------------------------+
| revenue/profit by state                     | Regional Profit - ranked bar           |
|                                             +----------------------------------------+
|                                             | State Performance - Top 10 bar         |
+---------------------------------------------+----------------------------------------+
```

### 4.4 Regional Revenue - ranked horizontal bar chart

**Fields**

- Y-axis: `customers[region]`.
- X-axis: `[Net Revenue]`, or `[Revenue Before Refunds]` until refunds are related correctly to customer geography.
- Tooltip: Orders, Customers, AOV, Revenue Share %, YoY %, Gross Margin %.
- Sort descending by revenue.

**Why selected:** The five regions need precise magnitude comparison. A ranked bar is more reliable for comparison than using geographic area or bubble size alone.

### 4.5 Regional Profit - ranked horizontal bar chart

**Fields**

- Y-axis: `customers[region]`.
- X-axis: `[Gross Profit after adjustments]`.
- Tooltip: Revenue, Gross Margin %, Profit Share %, Profit YoY %.
- Sort descending by profit.

**Why selected:** Revenue and profit rankings can differ. A separate chart prevents revenue scale from hiding the profit result and makes economically important regions visible.

**Formatting:** Use teal for positive profit. Use red only if a region is genuinely negative. Keep the regional order independent in each chart and show rank in the tooltip.

### 4.6 State Performance - Top 10 horizontal bar chart

**Fields**

- Y-axis: `customers[state]`.
- X-axis: a field parameter containing Revenue, Profit, Orders, and Customers.
- Visual filter: Top 10 by the selected metric.
- Tooltip: Region, full State name, Revenue, Profit, Margin %, Orders, Customers, AOV, YoY %.

**Why selected:** State names and values are easy to scan in a ranked bar, and the field parameter supports multiple territory-planning questions without duplicating visuals.

**Formatting:** Show the selected Region as a subtitle. Use state abbreviations on the axis but full names in tooltips. Provide a drill-through to State Detail.

### 4.7 Geographic map

**Visual:** **Azure Maps** visual. Do not create a legacy Map or Filled Map visual.

**Recommended default layer:** Bubble layer by State.

- Location: a full State name field categorized as **State or Province**.
- Country: a constant or dimension value `United States`, categorized as **Country/Region**, to remove state-name ambiguity.
- Bubble size: `[Net Revenue]`.
- Bubble color: `[Gross Margin %]` using three documented bands rather than a continuous red-green scale.
- Tooltip: Revenue, Profit, Margin, Orders, Customers, AOV, YoY %.

**Optional map metric selector:** Revenue, Profit, Orders, and Customers. Keep the selected metric in the visual title.

**Why selected:** The map reveals geographic concentration and neighboring state patterns that ranked bars cannot. Bubbles encode magnitude without implying that larger states generated more revenue merely because they occupy more area.

**Map formatting and behavior**

- Initial extent: continental United States; include Alaska and Hawaii only when they have data.
- Use 40-55% bubble transparency so overlapping points remain visible.
- Keep the basemap light and labels readable.
- Selecting a state cross-filters the regional and state ranking charts.
- Do not use latitude/longitude unless values come from a verified geographic source.
- For a growth-focused bookmark, use a filled layer with a diverging scale centered at 0% YoY and always show the numeric YoY value in the tooltip.

## 5. Slicers and filters

### Product page visible slicers

- Date: relative date or Between; synced across all pages.
- Category: dropdown with search and Select all.
- Brand: dropdown with search.
- Channel: dropdown or horizontal button slicer.

More filters: Subcategory, Product, Margin Tier, Product Status, and State.

### Regional page visible slicers

- Date: synced.
- Region: dropdown or five-button slicer.
- State: searchable dropdown.
- Channel: synced.

More filters: City, Customer Segment, Product Category, Store, and Sales Team.

### Filter rules

- Count revenue only for `Completed` and `Shipped` orders.
- Apply Top N only to the Top Products and State Performance visuals.
- Do not silently exclude zero-sales products from the Product matrix; provide a Selling/No Sales toggle if required.
- Use Edit interactions so metric selectors do not get filtered by chart selections.
- Hide the standard Filters pane for report consumers after testing.

## 6. Navigation and drill-through

Use the shared Page Navigator in this order:

1. Executive Overview
2. Revenue & Margin
3. Product Performance
4. Customer Insights
5. Regional Performance
6. Sales Team
7. Returns

Add Back buttons to Product Detail and State Detail drill-through pages. Preserve Date and Channel during drill-through and pass Product or State as the drill-through context.

## 7. Color and formatting

| Role | Color | Use |
|---|---|---|
| Primary blue | `#2F6BFF` | Revenue, current period, selected metric |
| Teal | `#0F8B8D` | Profit and healthy margin |
| Amber | `#F59E0B` | Watch states and medium margin |
| Red | `#D64550` | Negative growth, loss, or low margin only |
| Navy | `#12304A` | Headers and active navigation |
| Gray | `#667085` | Prior period and secondary text |

- Avoid 3D charts, gauges, word clouds, and pies for product/category comparison.
- Use display units consistently: currency in K/M, margin and growth to one decimal, whole-number units and orders.
- Keep gridlines light and remove unnecessary chart borders.
- Use report-page tooltips for exact values and definitions.

## 8. Accessibility

- Add alt text describing the visual's purpose and current metric.
- Set keyboard tab order to match the page reading order.
- Pair all warning colors with signs, arrows, labels, or icons.
- Maintain at least 4.5:1 text contrast.
- Do not rely on map color alone; include size, labels, and tooltip values.
- Ensure every slicer and button has a visible, meaningful label.

## 9. Model and implementation requirements

1. Use one-direction dimension-to-fact relationships in a star schema.
2. Mark the Date dimension as the model date table.
3. Set geographic data categories for Country, State, and City.
4. Add a Country column containing `United States` to support reliable state geocoding.
5. Use product and region measures from `Product_Regional_Performance_Measures.dax` plus the shared Executive measures.
6. Create disconnected Top N and metric-selector tables or Power BI field parameters.
7. Validate Region and State totals against `sql/06_regional_analysis.sql`.
8. Validate product and category totals against `sql/05_product_performance.sql`.
9. Confirm that Product Category and customer geography filter processed refunds before labeling a visual Net Revenue or Profit after adjustments.
10. Configure a phone layout: KPIs, primary ranking, category/region ranking, then details. Put the map after the ranked regional bar on mobile.

## 10. Acceptance checklist

- Product and Regional pages use the shared theme and navigation.
- Top Products defaults to Top 10 Revenue and responds to the metric selector.
- Category Sales compares equal-length current and prior-year periods.
- Regional Revenue and Regional Profit reconcile to source queries.
- State names geocode correctly and no locations resolve outside the United States.
- Map selections cross-filter the regional and state rankings intentionally.
- Product and State drill-through pages preserve expected filters.
- Tooltips, tab order, alt text, mobile layout, and Reset filters are complete.
- No visual is labeled Net Revenue by Product/Region until refund filtering is verified at that grain.
