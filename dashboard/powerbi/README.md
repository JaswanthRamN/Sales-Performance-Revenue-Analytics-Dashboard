# Sales Performance Power BI Project

This folder contains an actual Power BI Project (PBIP), including the report definition and semantic model.

## Open the report

1. Install a recent Power BI Desktop version with Power BI Project support.
2. Double-click `SalesPerformance.pbip`.
3. Select **Refresh** if Power BI Desktop does not refresh the imported CSV extracts automatically.

The semantic model uses absolute CSV paths generated for the current workspace. If the repository is moved, rebuild the project:

```powershell
python python/build_powerbi_project.py
```

## Implemented pages

- Executive Overview
- Customer Overview
- Retention & Churn
- Product Performance
- Regional Performance

## Generated model rows

- FactSales: 80,148
- FactRefunds: 5,979
- Products: 500
- Customers: 4,507
- Channels: 3
- Date: 1,096
- CohortRetention: 417

## Generated visuals

- azureMap: 1
- cardVisual: 5
- clusteredBarChart: 12
- columnChart: 1
- lineChart: 3
- slicer: 20
- textbox: 10

## Verification boundary

The project builder validates JSON syntax, page/visual IDs, visual bounds, required files, measure bindings, page count, slicer count, KPI cards, and the Azure Maps visual. Final rendering and data refresh must be verified in Power BI Desktop.
