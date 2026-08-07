# Power BI Dashboard Assets

This folder contains the implementation resources for the Power BI dashboards.

## Executive Dashboard

- `Executive_Dashboard_Specification.md` — page layout, visual selections, formatting, filters, and navigation.
- `Executive_Dashboard_Measures.dax` — reusable KPI and time-intelligence measures.
- `executive-theme.json` — Power BI color and typography theme.

## Customer Insights Dashboard

- `Customer_Insights_Dashboard_Specification.md` — two-page customer overview, retention, and churn design.
- `Customer_Insights_Measures.dax` — customer growth, new/returning, ranking, retention, repeat purchase, cohort, and churn measures.

## Product and Regional Performance Dashboards

- `Product_Regional_Performance_Dashboard_Specification.md` — Product Performance and Regional Performance layouts, visual choices, map guidance, interactions, filters, accessibility, and acceptance criteria.
- `Product_Regional_Performance_Measures.dax` — product/category ranking, Top N, regional/state ranking, shares, and metric-selector measures.

## Quick start

1. Import `executive-theme.json` from **View > Themes > Browse for themes** in Power BI Desktop.
2. Create the Date table and measures from `Executive_Dashboard_Measures.dax`.
3. Build the page using `Executive_Dashboard_Specification.md` as the layout guide.
4. Validate Revenue, Orders, Profit, and AOV against the source database before publishing.
5. Create the Customer Insights pages using `Customer_Insights_Dashboard_Specification.md` and `Customer_Insights_Measures.dax`.
6. Create the Product and Regional pages using `Product_Regional_Performance_Dashboard_Specification.md` and `Product_Regional_Performance_Measures.dax`.
