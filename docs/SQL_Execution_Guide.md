# SQL execution guide

The SQL folder is organised by analysis purpose. Run schema and validation scripts before using analytical queries.

| File | Purpose | Run order |
| --- | --- | --- |
| `01_schema_create.sql` | Creates relational tables, constraints, and indexes | 1 |
| `02_data_import.sql` | Reference import patterns | 2, when loading outside Python |
| `03_validation_queries.sql` | Data-quality and integrity checks | 3 |
| `04_revenue_analysis.sql` | Revenue, growth, refund, and profitability analysis | After load |
| `05_product_performance.sql` | Product and category analysis | After load |
| `05_customer_analytics.sql` | Customer KPI analysis | After load |
| `06_regional_analysis.sql` | Regional and state analysis | After load |
| `07_customer_analytics.sql` | Customer lifecycle, churn, retention, and RFM analysis | After load |

## Naming improvement queued

Two scripts currently use the `05` prefix and two are named `customer_analytics`. Before treating this as a migration sequence, rename them to unique ordered filenames and update any references. The current filenames are retained to avoid breaking existing project references.

## SQL compatibility

The analysis queries use SQLite functions such as `strftime`. The current supported runtime is SQLite. For PostgreSQL, SQL Server, or MySQL, create dialect-specific query variants and run them in CI against the target engine.
