# Data lineage and operating controls

```mermaid
flowchart LR
    A[Synthetic retail data generator] --> B[data/raw CSV files]
    B --> C[Data quality assessment]
    B --> D[Cleaning pipeline]
    D --> E[data/processed clean CSV files]
    E --> F[SQLite sales_analytics database]
    E --> G[Customer analytics]
    G --> H[Analytics CSV files]
    F --> I[PBIP builder]
    H --> I
    I --> J[Power BI semantic model and five-page report]
```

## Control points

| Stage | Control | Evidence |
| --- | --- | --- |
| Raw data | Profile missing values, duplicates, ranges, and referential integrity | `python/data_quality_assessment.py` |
| Cleaning | Record row-count impact and validate allowed values | `python/data_cleaning_pipeline.py` |
| Database | Check primary keys, foreign keys, and in-store shipping rule | `python/load_to_database.py` and `sql/03_validation_queries.sql` |
| Metrics | Reconcile gross revenue, discounts, refunds, and net revenue | `docs/KPI_Definitions_and_Reconciliation.md` |
| Power BI | Validate PBIP JSON and review refresh/rendering in Desktop | `scripts/validate_project.ps1` and Power BI Desktop UAT |

## Release checklist

1. Run the data pipeline from a clean workspace.
2. Save validation output with the release date.
3. Reconcile finance KPIs before publishing.
4. Rebuild PBIP extracts after moving the repository.
5. Refresh, inspect, and accessibility-test the report in Power BI Desktop.
