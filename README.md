# Sales Performance & Revenue Analytics Dashboard

[![Validate project](https://github.com/JaswanthRamN/Sales-Performance-Revenue-Analytics-Dashboard/actions/workflows/validate.yml/badge.svg)](https://github.com/JaswanthRamN/Sales-Performance-Revenue-Analytics-Dashboard/actions/workflows/validate.yml)

An end-to-end retail analytics portfolio project that converts synthetic sales data into governed datasets, SQL analysis, customer insights, and a five-page Power BI report.

## What this project delivers

- Data generation, quality assessment, cleaning, and SQLite loading in Python.
- Revenue, product, regional, and customer-lifecycle analysis in SQL.
- A Power BI Project (PBIP) with Executive, Customer, Retention & Churn, Product, and Regional pages.
- Business requirements, data dictionary, final project report, and leadership presentation outline.

> **Data note:** the retail data in this repository is generated for demonstration and portfolio use. It is not production or customer data.

## Tech stack

| Tool | Use |
| --- | --- |
| Python, Pandas, NumPy | Data generation, cleaning, analytics |
| SQLite, SQLAlchemy, SQL | Data storage, validation, and analysis |
| Power BI, DAX | Semantic model and interactive reporting |
| Markdown | Project documentation and executive communication |

## Repository structure

```text
├── dashboard/       Power BI specifications, DAX, theme, and PBIP project
├── data/            Raw, processed, analytics, and local SQLite data assets
├── docs/            Requirements, dictionary, final report, and document index
├── presentation/    Leadership presentation outline
├── python/          Data generation, ETL, analytics, and PBIP builder scripts
├── scripts/         Repeatable project validation commands
├── sql/             Schema, validation, and analysis queries
└── notebooks/       Optional exploratory analysis
```

## Quick start

### Prerequisites

- Python 3.10+
- Power BI Desktop with Power BI Project support (to open the report)

### Set up the Python environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### Rebuild the analytical assets

Run these commands from the repository root. Each stage depends on the previous one.

```powershell
python python/generate_retail_data.py
python python/data_quality_assessment.py
python python/data_cleaning_pipeline.py
python python/load_to_database.py --db sqlite
python python/customer_analytics.py
python python/build_powerbi_project.py
```

### Open the Power BI report

Open [SalesPerformance.pbip](dashboard/powerbi/SalesPerformance.pbip) in Power BI Desktop. If the repository was moved or cloned to a different location, rebuild it first with `python python/build_powerbi_project.py` so the generated CSV paths are updated.

## Key findings

From the synthetic retail dataset, Jan–Jun 2025 vs. Jan–Jun 2024 (illustrative, not a real retailer). Full detail in the [final project report](docs/Final_Project_Report.md).

- **Profit quality improved.** Net revenue grew 1.6% to $8.64M while gross profit grew 3.2% to $3.80M, lifting gross margin 0.7 points to 44.0%. Lower refunds (about $36.9K less) helped.
- **Momentum faded in Q2.** Monthly net revenue fell from $1.62M in January to $1.32M in June, with declines in April, May and June.
- **Revenue is concentrated.** Electronics and Home & Kitchen make up about 70% of gross revenue; Online is the largest channel at 45.6%.
- **Clothing is the margin leader** at 50.1% pre-adjustment margin, above the portfolio average.
- **Retention is the biggest risk.** Purchasing customers grew only 0.3%, and the 90-day churn snapshot flags 1,869 of 4,506 customers (41.5%).

**Recommended next steps:** a second-half revenue recovery plan, a win-back program at 60/75/90 days since last purchase prioritized by RFM segment, discount guardrails in the two largest categories, and refund rate added to the monthly executive review.

## Report pages and KPIs

| Page | Focus |
| --- | --- |
| Executive Overview | Revenue, orders, profit, average order value, monthly trend |
| Customer Overview | Growth, segmentation, new vs. returning, top customers |
| Retention & Churn | Cohorts, repeat purchase, active/churned customer risk |
| Product Performance | Top products, category sales, margin |
| Regional Performance | Revenue, profit, state and regional results |

## Documentation

Start with the [documentation index](docs/README.md). The Power BI-specific build and validation details are in [dashboard/powerbi/README.md](dashboard/powerbi/README.md).
Review [data lineage and release controls](docs/Data_Lineage.md) and the [KPI reconciliation policy](docs/KPI_Definitions_and_Reconciliation.md) before publishing results.

## Portfolio visuals

The report was refreshed and visually reviewed in Power BI Desktop. Portfolio-ready captures for all five pages are available under [assets/screenshots](assets/screenshots/README.md).

![Sales Performance Executive Overview](assets/screenshots/executive-overview.png)

## Validation

Run the lightweight structural checks with:

```powershell
.\scripts\validate_project.ps1
```

This validates Python syntax and the Power BI project metadata. The checked-in screenshots provide the latest visual-refresh evidence; repeat the Desktop refresh after changing data or model definitions.

## Limitations

- Source and processed datasets are generated artifacts and are intentionally excluded from Git.
- The PBIP uses generated absolute CSV paths; rebuild after moving the repository.
- Azure Maps requires a signed-in Power BI Desktop session. The remaining Regional Performance visuals render without sign-in.

## License

Licensed under the [MIT License](LICENSE).
