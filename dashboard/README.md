# Power BI Dashboard Assets

This folder contains the implementation resources for the Power BI dashboards.

## Actual Power BI Project

- `powerbi/SalesPerformance.pbip` — openable Power BI Project containing the semantic model and five implemented report pages.
- `powerbi/README.md` — refresh instructions, implemented pages, model row counts, and generated visual inventory.
- `../python/build_powerbi_project.py` — reproducibly rebuilds the PBIP and dashboard-ready CSV extracts from `data/sales_analytics.db`.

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

1. Open `powerbi/SalesPerformance.pbip` in Power BI Desktop.
2. Select **Refresh** to load the generated CSV extracts if Power BI does not refresh automatically.
3. If the repository has moved, run `python/build_powerbi_project.py` with Python and reopen the PBIP.
4. Use the specification and standalone DAX files as documentation for further customization.
