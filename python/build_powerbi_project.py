"""Build the repository's Power BI Project (PBIP) and dashboard-ready extracts.

The generated project is stored in ``dashboard/powerbi`` and can be opened by
double-clicking ``SalesPerformance.pbip`` in Power BI Desktop.

This script uses only the Python standard library so the PBIP can be rebuilt
without installing project-specific packages.
"""

from __future__ import annotations

import csv
import hashlib
import json
import shutil
import sqlite3
from collections.abc import Sequence
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
DATABASE = ROOT / "data" / "sales_analytics.db"
ANALYTICS = ROOT / "data" / "processed" / "analytics"
EXTRACTS = ROOT / "data" / "processed" / "powerbi"
PROJECT = ROOT / "dashboard" / "powerbi"
REPORT_NAME = "SalesPerformance"
REPORT_DIR = PROJECT / f"{REPORT_NAME}.Report"
MODEL_DIR = PROJECT / f"{REPORT_NAME}.SemanticModel"
DEFINITION_DIR = REPORT_DIR / "definition"
PAGES_DIR = DEFINITION_DIR / "pages"
TABLES_DIR = MODEL_DIR / "definition" / "tables"
THEME_FILE = "ExecutiveNavyTeal-a10b20c3.json"
MEASURES_TABLE = "KpiMeasures"


def write_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content.rstrip() + "\n", encoding="utf-8")


def write_json(path: Path, content: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(content, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def read_csv_index(path: Path, key: str) -> dict[str, dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return {row[key]: row for row in csv.DictReader(handle)}


def csv_value(column: str, value: Any) -> Any:
    """Format date columns as ISO dates so Power BI can import them as type date."""
    if value is None:
        return ""
    if column == "date" or column.endswith("_date"):
        return str(value)[:10]
    return value


def export_query(connection: sqlite3.Connection, query: str, path: Path) -> int:
    cursor = connection.execute(query)
    headers = [item[0] for item in cursor.description]
    path.parent.mkdir(parents=True, exist_ok=True)
    count = 0
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(headers)
        for row in cursor:
            writer.writerow([csv_value(header, value) for header, value in zip(headers, row)])
            count += 1
    return count


def build_extracts() -> dict[str, int]:
    EXTRACTS.mkdir(parents=True, exist_ok=True)
    rfm = read_csv_index(ANALYTICS / "rfm_segmentation.csv", "customer_id")
    churn = read_csv_index(ANALYTICS / "customer_churn.csv", "customer_id")
    counts: dict[str, int] = {}

    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    try:
        counts["FactSales"] = export_query(
            connection,
            """
            WITH line_base AS (
                SELECT
                    oi.order_item_id,
                    oi.order_id,
                    o.order_date,
                    COALESCE(o.customer_id, 'GUEST') AS customer_id,
                    oi.product_id,
                    o.channel,
                    oi.quantity,
                    oi.line_total,
                    o.discount_amount,
                    p.unit_cost,
                    SUM(oi.line_total) OVER (PARTITION BY oi.order_id) AS order_line_total
                FROM order_items oi
                JOIN orders o ON o.order_id = oi.order_id
                JOIN products p ON p.product_id = oi.product_id
                WHERE o.order_status IN ('Completed', 'Shipped')
            )
            SELECT
                order_item_id,
                order_id,
                order_date,
                customer_id,
                product_id,
                channel,
                quantity,
                ROUND(line_total, 2) AS line_revenue,
                ROUND(
                    CASE
                        WHEN order_line_total = 0 THEN 0
                        ELSE discount_amount * line_total / order_line_total
                    END,
                    4
                ) AS allocated_order_discount,
                ROUND(quantity * unit_cost, 2) AS cogs,
                ROUND(line_total - quantity * unit_cost, 2) AS gross_profit_before_adjustments
            FROM line_base
            ORDER BY order_date, order_id, order_item_id
            """,
            EXTRACTS / "fact_sales.csv",
        )

        counts["FactRefunds"] = export_query(
            connection,
            """
            SELECT
                r.return_id,
                r.return_date,
                r.order_item_id,
                r.order_id,
                COALESCE(r.customer_id, 'GUEST') AS customer_id,
                oi.product_id,
                o.channel,
                ROUND(r.refund_amount, 2) AS refund_amount,
                r.refund_status
            FROM returns r
            JOIN order_items oi ON oi.order_item_id = r.order_item_id
            JOIN orders o ON o.order_id = r.order_id
            ORDER BY r.return_date, r.return_id
            """,
            EXTRACTS / "fact_refunds.csv",
        )

        counts["Products"] = export_query(
            connection,
            """
            SELECT
                product_id,
                product_name,
                category,
                subcategory,
                brand,
                unit_price,
                unit_cost,
                stock_quantity,
                is_active
            FROM products
            ORDER BY product_id
            """,
            EXTRACTS / "dim_products.csv",
        )

        purchase_stats = {
            row["customer_id"]: dict(row)
            for row in connection.execute(
                """
                SELECT
                    customer_id,
                    MIN(order_date) AS first_purchase_date,
                    MAX(order_date) AS last_purchase_date,
                    COUNT(DISTINCT order_id) AS lifetime_order_count
                FROM orders
                WHERE customer_id IS NOT NULL
                  AND order_status IN ('Completed', 'Shipped')
                GROUP BY customer_id
                """
            )
        }

        customer_headers = [
            "customer_id",
            "customer_name",
            "region",
            "state",
            "state_location",
            "city",
            "country",
            "customer_segment",
            "registration_date",
            "is_active",
            "first_purchase_date",
            "last_purchase_date",
            "lifetime_order_count",
            "rfm_segment",
            "rfm_frequency",
            "rfm_monetary",
            "rfm_recency_days",
            "churn_status",
            "days_since_last_order",
        ]
        customer_rows: list[list[Any]] = []
        for row in connection.execute(
            """
            SELECT customer_id, first_name, last_name, region, state, city,
                   customer_segment, registration_date, is_active
            FROM customers
            ORDER BY customer_id
            """
        ):
            customer_id = row["customer_id"]
            rfm_row = rfm.get(customer_id, {})
            churn_row = churn.get(customer_id, {})
            stats = purchase_stats.get(customer_id, {})
            customer_rows.append(
                [
                    customer_id,
                    f"{row['first_name']} {row['last_name']}",
                    row["region"],
                    row["state"],
                    f"{row['state']}, United States",
                    row["city"],
                    "United States",
                    row["customer_segment"],
                    csv_value("registration_date", row["registration_date"]),
                    row["is_active"],
                    csv_value("first_purchase_date", stats.get("first_purchase_date", "")),
                    csv_value("last_purchase_date", stats.get("last_purchase_date", "")),
                    stats.get("lifetime_order_count", 0),
                    rfm_row.get("rfm_segment", "Unclassified"),
                    rfm_row.get("frequency", 0),
                    rfm_row.get("monetary", 0),
                    rfm_row.get("recency_days", ""),
                    churn_row.get("churn_status", "Unknown"),
                    churn_row.get("days_since_last_order", ""),
                ]
            )
        customer_rows.append(
            [
                "GUEST",
                "Guest Customer",
                "Unknown",
                "",
                "",
                "",
                "United States",
                "Guest",
                "",
                1,
                "",
                "",
                0,
                "Unclassified",
                0,
                0,
                "",
                "Unknown",
                "",
            ]
        )
        customer_path = EXTRACTS / "dim_customers.csv"
        with customer_path.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.writer(handle, lineterminator="\n")
            writer.writerow(customer_headers)
            writer.writerows(customer_rows)
        counts["Customers"] = len(customer_rows)

        channel_path = EXTRACTS / "dim_channels.csv"
        with channel_path.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.writer(handle, lineterminator="\n")
            writer.writerow(["channel"])
            for channel in ("Online", "In-Store", "Marketplace"):
                writer.writerow([channel])
        counts["Channels"] = 3

        min_date_text, max_date_text = connection.execute(
            """
            SELECT MIN(event_date), MAX(event_date)
            FROM (
                SELECT order_date AS event_date FROM orders
                UNION ALL
                SELECT return_date AS event_date FROM returns
            )
            """
        ).fetchone()
        first_date = datetime.fromisoformat(min_date_text).date().replace(month=1, day=1)
        last_source_date = datetime.fromisoformat(max_date_text).date()
        last_date = date(last_source_date.year, 12, 31)
        date_path = EXTRACTS / "dim_date.csv"
        date_count = 0
        with date_path.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.writer(handle, lineterminator="\n")
            writer.writerow(
                [
                    "date",
                    "year",
                    "quarter",
                    "month_number",
                    "month_name",
                    "month_start",
                    "month_year",
                    "year_month_sort",
                ]
            )
            current = first_date
            while current <= last_date:
                writer.writerow(
                    [
                        current.isoformat(),
                        current.year,
                        f"Q{((current.month - 1) // 3) + 1}",
                        current.month,
                        current.strftime("%b"),
                        current.replace(day=1).isoformat(),
                        current.strftime("%b %Y"),
                        current.year * 100 + current.month,
                    ]
                )
                current += timedelta(days=1)
                date_count += 1
        counts["Date"] = date_count

        cohort_source = ANALYTICS / "cohort_retention.csv"
        cohort_target = EXTRACTS / "cohort_retention.csv"
        shutil.copyfile(cohort_source, cohort_target)
        with cohort_source.open("r", encoding="utf-8-sig") as handle:
            counts["CohortRetention"] = max(sum(1 for _ in handle) - 1, 0)
    finally:
        connection.close()

    return counts


ColumnSpec = tuple[str, str, str, bool, bool, str | None]


def csv_partition(name: str, path: Path, columns: Sequence[tuple[str, str]]) -> str:
    transform = ", ".join(f'{{"{column}", {m_type}}}' for column, m_type in columns)
    return (
        f"\tpartition {name} = m\n"
        "\t\tmode: import\n"
        "\t\tsource =\n"
        "\t\t\tlet\n"
        f'\t\t\t\tSource = Csv.Document(File.Contents("{path.resolve()}"), '
        f'[Delimiter=",", Columns={len(columns)}, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),\n'
        "\t\t\t\tHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),\n"
        f"\t\t\t\tTyped = Table.TransformColumnTypes(Headers, {{{transform}}}, \"en-US\")\n"
        "\t\t\tin\n"
        "\t\t\t\tTyped"
    )


def table_tmdl(
    name: str,
    path: Path,
    columns: Sequence[ColumnSpec],
    *,
    data_category: str | None = None,
) -> str:
    lines = [f"table {name}"]
    if data_category:
        lines.append(f"\tdataCategory: {data_category}")
    m_columns: list[tuple[str, str]] = []
    m_type_by_tmdl = {
        "string": "type text",
        "int64": "Int64.Type",
        "decimal": "Currency.Type",
        "double": "type number",
        "dateTime": "type date",
        "boolean": "type logical",
    }
    for display, source, data_type, hidden, is_key, sort_by in columns:
        lines.extend(["", f"\tcolumn '{display}'", f"\t\tdataType: {data_type}"])
        if hidden:
            lines.append("\t\tisHidden")
        if is_key:
            lines.append("\t\tisKey")
        lines.append("\t\tsummarizeBy: none")
        lines.append(f"\t\tsourceColumn: {source}")
        if sort_by:
            lines.append(f"\t\tsortByColumn: '{sort_by}'")
        m_columns.append((source, m_type_by_tmdl[data_type]))
    lines.extend(["", csv_partition(name, path, m_columns)])
    return "\n".join(lines)


def build_semantic_model() -> set[str]:
    TABLES_DIR.mkdir(parents=True, exist_ok=True)
    # Power BI Desktop can add auto date/time tables to a PBIP while it is open.
    # They are not part of this model (which has an explicit Date dimension), and
    # stale variation-only tables make Desktop reject the project on the next
    # open. Remove those generated artifacts before rebuilding the model.
    for pattern in ("LocalDateTable_*.tmdl", "DateTableTemplate_*.tmdl"):
        for generated_table in TABLES_DIR.glob(pattern):
            generated_table.unlink()

    write_json(
        MODEL_DIR / ".platform",
        {
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/gitIntegration/platformProperties/2.0.0/schema.json",
            "metadata": {
                "type": "SemanticModel",
                "displayName": "Sales Performance Semantic Model",
                "description": "Import model for the Sales Performance Power BI dashboard.",
            },
            "config": {
                "version": "2.0",
                "logicalId": "6ed97cb0-32f0-4d89-8d4f-c19924c4ca6a",
            },
        },
    )
    write_json(
        MODEL_DIR / "definition.pbism",
        {
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/semanticModel/definitionProperties/1.0.0/schema.json",
            "version": "4.2",
            "settings": {"qnaEnabled": True},
        },
    )
    write_text(
        MODEL_DIR / "definition" / "database.tmdl",
        """database 3c8b5984-654b-48a8-a588-406fc127a652
\tcompatibilityLevel: 1702
\tcompatibilityMode: powerBI
\tlanguage: 1033""",
    )
    tables = [
        "Date",
        "Customers",
        "Products",
        "Channels",
        "FactSales",
        "FactRefunds",
        "CohortRetention",
        MEASURES_TABLE,
    ]
    model_lines = [
        "model Model",
        "\tculture: en-US",
        "\tdefaultPowerBIDataSourceVersion: powerBI_V3",
        "\tsourceQueryCulture: en-US",
        "",
    ] + [f"ref table {table}" for table in tables]
    write_text(MODEL_DIR / "definition" / "model.tmdl", "\n".join(model_lines))

    write_text(
        TABLES_DIR / "Date.tmdl",
        table_tmdl(
            "Date",
            EXTRACTS / "dim_date.csv",
            [
                ("Date", "date", "dateTime", False, True, None),
                ("Year", "year", "int64", False, False, None),
                ("Quarter", "quarter", "string", False, False, None),
                ("Month Number", "month_number", "int64", True, False, None),
                ("Month Name", "month_name", "string", False, False, "Month Number"),
                ("Month Start", "month_start", "dateTime", False, False, None),
                ("Month Year", "month_year", "string", False, False, "Year Month Sort"),
                ("Year Month Sort", "year_month_sort", "int64", True, False, None),
            ],
            data_category="Time",
        ),
    )
    write_text(
        TABLES_DIR / "Customers.tmdl",
        table_tmdl(
            "Customers",
            EXTRACTS / "dim_customers.csv",
            [
                ("Customer ID", "customer_id", "string", True, True, None),
                ("Customer Name", "customer_name", "string", False, False, None),
                ("Region", "region", "string", False, False, None),
                ("State", "state", "string", False, False, None),
                ("State Location", "state_location", "string", False, False, None),
                ("City", "city", "string", False, False, None),
                ("Country", "country", "string", True, False, None),
                ("Customer Segment", "customer_segment", "string", False, False, None),
                ("Registration Date", "registration_date", "dateTime", True, False, None),
                ("Is Active", "is_active", "int64", True, False, None),
                ("First Purchase Date", "first_purchase_date", "dateTime", True, False, None),
                ("Last Purchase Date", "last_purchase_date", "dateTime", False, False, None),
                ("Lifetime Order Count", "lifetime_order_count", "int64", False, False, None),
                ("RFM Segment", "rfm_segment", "string", False, False, None),
                ("RFM Frequency", "rfm_frequency", "int64", True, False, None),
                ("RFM Monetary", "rfm_monetary", "decimal", True, False, None),
                ("RFM Recency Days", "rfm_recency_days", "int64", False, False, None),
                ("Churn Status", "churn_status", "string", False, False, None),
                ("Days Since Last Order", "days_since_last_order", "int64", False, False, None),
            ],
        ),
    )
    write_text(
        TABLES_DIR / "Products.tmdl",
        table_tmdl(
            "Products",
            EXTRACTS / "dim_products.csv",
            [
                ("Product ID", "product_id", "string", True, True, None),
                ("Product Name", "product_name", "string", False, False, None),
                ("Category", "category", "string", False, False, None),
                ("Subcategory", "subcategory", "string", False, False, None),
                ("Brand", "brand", "string", False, False, None),
                ("Unit Price", "unit_price", "decimal", False, False, None),
                ("Unit Cost", "unit_cost", "decimal", True, False, None),
                ("Stock Quantity", "stock_quantity", "int64", False, False, None),
                ("Is Active", "is_active", "int64", True, False, None),
            ],
        ),
    )
    write_text(
        TABLES_DIR / "Channels.tmdl",
        table_tmdl(
            "Channels",
            EXTRACTS / "dim_channels.csv",
            [("Channel", "channel", "string", False, True, None)],
        ),
    )
    write_text(
        TABLES_DIR / "FactSales.tmdl",
        table_tmdl(
            "FactSales",
            EXTRACTS / "fact_sales.csv",
            [
                ("Order Item ID", "order_item_id", "string", True, True, None),
                ("Order ID", "order_id", "string", True, False, None),
                ("Order Date", "order_date", "dateTime", True, False, None),
                ("Customer ID", "customer_id", "string", True, False, None),
                ("Product ID", "product_id", "string", True, False, None),
                ("Channel", "channel", "string", True, False, None),
                ("Quantity", "quantity", "int64", False, False, None),
                ("Line Revenue", "line_revenue", "decimal", False, False, None),
                ("Allocated Order Discount", "allocated_order_discount", "decimal", False, False, None),
                ("COGS", "cogs", "decimal", True, False, None),
                ("Gross Profit Before Adjustments", "gross_profit_before_adjustments", "decimal", False, False, None),
            ],
        ),
    )
    write_text(
        TABLES_DIR / "FactRefunds.tmdl",
        table_tmdl(
            "FactRefunds",
            EXTRACTS / "fact_refunds.csv",
            [
                ("Return ID", "return_id", "string", True, True, None),
                ("Return Date", "return_date", "dateTime", True, False, None),
                ("Order Item ID", "order_item_id", "string", True, False, None),
                ("Order ID", "order_id", "string", True, False, None),
                ("Customer ID", "customer_id", "string", True, False, None),
                ("Product ID", "product_id", "string", True, False, None),
                ("Channel", "channel", "string", True, False, None),
                ("Refund Amount", "refund_amount", "decimal", False, False, None),
                ("Refund Status", "refund_status", "string", False, False, None),
            ],
        ),
    )
    write_text(
        TABLES_DIR / "CohortRetention.tmdl",
        table_tmdl(
            "CohortRetention",
            EXTRACTS / "cohort_retention.csv",
            [
                ("Cohort Month", "cohort_month", "string", False, False, None),
                ("Months Since First Purchase", "period", "int64", False, False, None),
                ("Customers", "customers", "int64", False, False, None),
                ("Cohort Size", "cohort_size", "int64", False, False, None),
                ("Retention Pct", "retention_pct", "double", False, False, None),
            ],
        ),
    )

    relationships = """relationship 'Sales Date'
\tfromColumn: FactSales.'Order Date'
\ttoColumn: Date.Date
\tcrossFilteringBehavior: oneDirection

relationship 'Refund Date'
\tfromColumn: FactRefunds.'Return Date'
\ttoColumn: Date.Date
\tcrossFilteringBehavior: oneDirection

relationship 'Sales Customer'
\tfromColumn: FactSales.'Customer ID'
\ttoColumn: Customers.'Customer ID'
\tcrossFilteringBehavior: oneDirection

relationship 'Refund Customer'
\tfromColumn: FactRefunds.'Customer ID'
\ttoColumn: Customers.'Customer ID'
\tcrossFilteringBehavior: oneDirection

relationship 'Sales Product'
\tfromColumn: FactSales.'Product ID'
\ttoColumn: Products.'Product ID'
\tcrossFilteringBehavior: oneDirection

relationship 'Refund Product'
\tfromColumn: FactRefunds.'Product ID'
\ttoColumn: Products.'Product ID'
\tcrossFilteringBehavior: oneDirection

relationship 'Sales Channel'
\tfromColumn: FactSales.Channel
\ttoColumn: Channels.Channel
\tcrossFilteringBehavior: oneDirection

relationship 'Refund Channel'
\tfromColumn: FactRefunds.Channel
\ttoColumn: Channels.Channel
\tcrossFilteringBehavior: oneDirection
    """
    write_text(MODEL_DIR / "definition" / "relationships.tmdl", relationships)

    money = "$#,##0;($#,##0);$0"
    count = "#,##0"
    percent = "0.0%;-0.0%;0.0%"
    measure_defs: list[tuple[str, str, str]] = [
        ("Gross Revenue", "SUM ( FactSales[Line Revenue] )", money),
        ("Order Discounts", "SUM ( FactSales[Allocated Order Discount] )", money),
        ("Revenue Before Refunds", "[Gross Revenue] - [Order Discounts]", money),
        ("Processed Refunds", 'CALCULATE ( SUM ( FactRefunds[Refund Amount] ), FactRefunds[Refund Status] = "Processed" )', money),
        ("Net Revenue", "[Revenue Before Refunds] - [Processed Refunds]", money),
        ("Gross Profit Before Adjustments", "SUM ( FactSales[Gross Profit Before Adjustments] )", money),
        ("Gross Profit after adjustments", "[Gross Profit Before Adjustments] - [Order Discounts] - [Processed Refunds]", money),
        ("Gross Margin %", "DIVIDE ( [Gross Profit after adjustments], [Net Revenue] )", percent),
        ("Revenue Orders", "DISTINCTCOUNT ( FactSales[Order ID] )", count),
        ("Units Sold", "SUM ( FactSales[Quantity] )", count),
        ("Average Order Value", "DIVIDE ( [Revenue Before Refunds], [Revenue Orders] )", money),
        ("Net Revenue PY", "CALCULATE ( [Net Revenue], SAMEPERIODLASTYEAR ( Date[Date] ) )", money),
        ("Net Revenue YoY %", "DIVIDE ( [Net Revenue] - [Net Revenue PY], [Net Revenue PY] )", percent),
        ("Revenue Before Refunds PY", "CALCULATE ( [Revenue Before Refunds], SAMEPERIODLASTYEAR ( Date[Date] ) )", money),
        ("Gross Profit PY", "CALCULATE ( [Gross Profit after adjustments], SAMEPERIODLASTYEAR ( Date[Date] ) )", money),
        ("Revenue Orders PY", "CALCULATE ( [Revenue Orders], SAMEPERIODLASTYEAR ( Date[Date] ) )", count),
        ("Average Order Value PY", "CALCULATE ( [Average Order Value], SAMEPERIODLASTYEAR ( Date[Date] ) )", money),
        ("Purchasing Customers", 'CALCULATE ( DISTINCTCOUNT ( FactSales[Customer ID] ), FactSales[Customer ID] <> "GUEST" )', count),
        ("Purchasing Customers PY", "CALCULATE ( [Purchasing Customers], SAMEPERIODLASTYEAR ( Date[Date] ) )", count),
        ("Customer Growth %", "DIVIDE ( [Purchasing Customers] - [Purchasing Customers PY], [Purchasing Customers PY] )", percent),
        (
            "New Customers",
            'VAR PeriodStart = MIN ( Date[Date] ) VAR PeriodEnd = MAX ( Date[Date] ) RETURN CALCULATE ( DISTINCTCOUNT ( FactSales[Customer ID] ), FactSales[Customer ID] <> "GUEST", FILTER ( Customers, Customers[First Purchase Date] >= PeriodStart && Customers[First Purchase Date] <= PeriodEnd ) )',
            count,
        ),
        ("Returning Customers", "MAX ( [Purchasing Customers] - [New Customers], 0 )", count),
        ("Customer Revenue", "[Revenue Before Refunds]", money),
        ("Churn Snapshot Customers", 'CALCULATE ( COUNTROWS ( Customers ), Customers[Customer ID] <> "GUEST", Customers[Churn Status] <> "Unknown" )', count),
        ("Churned Customers 90-Day", 'CALCULATE ( COUNTROWS ( Customers ), Customers[Churn Status] = "Churned" )', count),
        ("90-Day Churn Rate", "DIVIDE ( [Churned Customers 90-Day], [Churn Snapshot Customers] )", percent),
        ("90-Day Retention Rate", "1 - [90-Day Churn Rate]", percent),
        ("Repeat Buyers", 'CALCULATE ( COUNTROWS ( Customers ), Customers[Customer ID] <> "GUEST", Customers[Lifetime Order Count] >= 2 )', count),
        ("Lifetime Purchasing Customers", 'CALCULATE ( COUNTROWS ( Customers ), Customers[Customer ID] <> "GUEST", Customers[Lifetime Order Count] >= 1 )', count),
        ("Repeat Purchase Rate", "DIVIDE ( [Repeat Buyers], [Lifetime Purchasing Customers] )", percent),
        ("Cohort Retention %", "DIVIDE ( AVERAGE ( CohortRetention[Retention Pct] ), 100 )", percent),
        ("Days Since Last Order", "MAX ( Customers[Days Since Last Order] )", count),
        ("Selling Products", "DISTINCTCOUNT ( FactSales[Product ID] )", count),
        ("Geographic Customers", 'CALCULATE ( DISTINCTCOUNT ( FactSales[Customer ID] ), FactSales[Customer ID] <> "GUEST" )', count),
    ]
    measure_lines = [f"table {MEASURES_TABLE}"]
    for name, expression, format_string in measure_defs:
        measure_lines.extend(
            [
                "",
                f"\tmeasure '{name}' = {expression}",
                f"\t\tformatString: {format_string}",
            ]
        )
    measure_lines.extend(
        [
            "",
            "\tcolumn Dummy",
            "\t\tisHidden",
            "\t\tsourceColumn: [Dummy]",
            "",
            f"\tpartition {MEASURES_TABLE} = calculated",
            "\t\tmode: import",
            '\t\tsource = ROW ( "Dummy", BLANK () )',
        ]
    )
    legacy_measures_file = TABLES_DIR / "Measures.tmdl"
    if legacy_measures_file.exists():
        legacy_measures_file.unlink()
    write_text(TABLES_DIR / f"{MEASURES_TABLE}.tmdl", "\n".join(measure_lines))
    return {name for name, _, _ in measure_defs}


def lit_string(value: str) -> dict[str, Any]:
    return {"expr": {"Literal": {"Value": f"'{value}'"}}}


def lit_number(value: int) -> dict[str, Any]:
    return {"expr": {"Literal": {"Value": f"{value}D"}}}


def lit_bool(value: bool) -> dict[str, Any]:
    return {"expr": {"Literal": {"Value": "true" if value else "false"}}}


def solid_color(value: str) -> dict[str, Any]:
    return {"solid": {"color": lit_string(value)}}


def stable_id(label: str) -> str:
    return hashlib.sha1(label.encode("utf-8")).hexdigest()[:20]


def measure_projection(name: str) -> dict[str, Any]:
    return {
        "field": {
            "Measure": {
                "Expression": {"SourceRef": {"Entity": MEASURES_TABLE}},
                "Property": name,
            }
        },
        "queryRef": f"{MEASURES_TABLE}.{name}",
        "nativeQueryRef": name,
    }


def column_projection(table: str, column: str, *, active: bool = True) -> dict[str, Any]:
    return {
        "field": {
            "Column": {
                "Expression": {"SourceRef": {"Entity": table}},
                "Property": column,
            }
        },
        "queryRef": f"{table}.{column}",
        "nativeQueryRef": column,
        "active": active,
    }


def position(x: int, y: int, width: int, height: int, order: int) -> dict[str, int]:
    return {
        "x": x,
        "y": y,
        "z": order * 1000,
        "height": height,
        "width": width,
        "tabOrder": order,
    }


def container_objects(title: str | None = None, *, transparent: bool = False) -> dict[str, Any]:
    padding = 0 if transparent else 8
    objects: dict[str, Any] = {
        "background": [
            {
                "properties": {
                    "show": lit_bool(not transparent),
                    "color": solid_color("#FFFFFF"),
                    "transparency": lit_number(0),
                }
            }
        ],
        "border": [
            {
                "properties": {
                    "show": lit_bool(not transparent),
                    "color": solid_color("#DDE3EA"),
                    "radius": lit_number(8),
                }
            }
        ],
        "padding": [
            {
                "properties": {
                    "top": lit_number(padding),
                    "bottom": lit_number(padding),
                    "left": lit_number(padding),
                    "right": lit_number(padding),
                }
            }
        ],
    }
    if title:
        objects["title"] = [
            {
                "properties": {
                    "show": lit_bool(True),
                    "text": lit_string(title),
                    "fontSize": lit_number(13),
                    "fontColor": solid_color("#172033"),
                }
            }
        ]
    return objects


def textbox(label: str, text: str, x: int, y: int, width: int, height: int, order: int, size: int, color: str) -> dict[str, Any]:
    return {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.9.0/schema.json",
        "name": stable_id(label),
        "position": position(x, y, width, height, order),
        "visual": {
            "visualType": "textbox",
            "objects": {
                "general": [
                    {
                        "properties": {
                            "paragraphs": [
                                {
                                    "textRuns": [
                                        {
                                            "value": text,
                                            "textStyle": {
                                                "fontFamily": "Segoe UI Semibold" if size >= 16 else "Segoe UI",
                                                "fontSize": f"{size}pt",
                                                "color": color,
                                            },
                                        }
                                    ],
                                    "horizontalTextAlignment": "left",
                                }
                            ]
                        }
                    }
                ]
            },
            "visualContainerObjects": container_objects(transparent=True),
        },
    }


def card(label: str, measures: Sequence[str], x: int, y: int, width: int, height: int, order: int) -> dict[str, Any]:
    return {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.9.0/schema.json",
        "name": stable_id(label),
        "position": position(x, y, width, height, order),
        "visual": {
            "visualType": "cardVisual",
            "query": {
                "queryState": {
                    "Data": {"projections": [measure_projection(name) for name in measures]}
                }
            },
            "objects": {
                "outline": [
                    {"properties": {"show": lit_bool(False)}, "selector": {"id": "default"}}
                ],
                "cardCalloutArea": [
                    {
                        "properties": {
                            "show": lit_bool(True),
                            "paddingUniform": lit_number(10),
                            "rectangleRoundedCurve": lit_number(8),
                            "backgroundFillColor": solid_color("#FFFFFF"),
                            "backgroundTransparency": lit_number(0),
                        }
                    }
                ],
            },
            "visualContainerObjects": container_objects(transparent=True),
        },
    }


def slicer(
    label: str,
    table: str,
    column: str,
    mode: str,
    x: int,
    y: int,
    width: int,
    height: int,
    order: int,
) -> dict[str, Any]:
    return {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.9.0/schema.json",
        "name": stable_id(label),
        "position": position(x, y, width, height, order),
        "visual": {
            "visualType": "slicer",
            "query": {
                "queryState": {
                    "Values": {"projections": [column_projection(table, column)]}
                }
            },
            "objects": {
                "data": [{"properties": {"mode": lit_string(mode)}}],
                "header": [
                    {
                        "properties": {
                            "show": lit_bool(True),
                            "text": lit_string(label),
                        }
                    }
                ],
            },
            "visualContainerObjects": container_objects(),
        },
    }


def chart(
    label: str,
    visual_type: str,
    category_table: str,
    category_column: str,
    measures: Sequence[str],
    x: int,
    y: int,
    width: int,
    height: int,
    order: int,
) -> dict[str, Any]:
    objects: dict[str, Any] = {
        "categoryAxis": [{"properties": {"show": lit_bool(True)}}],
        "valueAxis": [
            {
                "properties": {
                    "show": lit_bool(True),
                    "gridlineStyle": lit_string("dotted"),
                }
            }
        ],
    }
    if "Bar" in visual_type or "Column" in visual_type:
        objects["labels"] = [{"properties": {"show": lit_bool(True)}}]
    return {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.9.0/schema.json",
        "name": stable_id(label),
        "position": position(x, y, width, height, order),
        "visual": {
            "visualType": visual_type,
            "query": {
                "queryState": {
                    "Category": {
                        "projections": [column_projection(category_table, category_column)]
                    },
                    "Y": {"projections": [measure_projection(name) for name in measures]},
                }
            },
            "objects": objects,
            "visualContainerObjects": container_objects(label),
        },
    }


def azure_map(label: str, x: int, y: int, width: int, height: int, order: int) -> dict[str, Any]:
    return {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.9.0/schema.json",
        "name": stable_id(label),
        "position": position(x, y, width, height, order),
        "visual": {
            "visualType": "azureMap",
            "query": {
                "queryState": {
                    "Category": {
                        "projections": [column_projection("Customers", "State Location")]
                    },
                    "Size": {
                        "projections": [{**measure_projection("Net Revenue"), "active": True}]
                    },
                }
            },
            "objects": {},
            "visualContainerObjects": container_objects(label),
        },
    }


def page_header(page_key: str, title: str, subtitle: str) -> list[dict[str, Any]]:
    return [
        textbox(f"{page_key}-title", title, 24, 16, 700, 42, 1, 24, "#172033"),
        textbox(f"{page_key}-subtitle", subtitle, 24, 60, 1000, 28, 2, 10, "#667085"),
    ]


def page_slicers(page_key: str, fields: Sequence[tuple[str, str, str, str]]) -> list[dict[str, Any]]:
    xs = [24, 376, 728, 1080]
    return [
        slicer(f"{page_key}-{label}", table, column, mode, xs[index], 104, 336, 80, 3 + index)
        for index, (label, table, column, mode) in enumerate(fields)
    ]


def build_report(measures: set[str]) -> None:
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    write_json(
        PROJECT / f"{REPORT_NAME}.pbip",
        {
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/pbip/pbipProperties/1.0.0/schema.json",
            "version": "1.0",
            "artifacts": [{"report": {"path": f"{REPORT_NAME}.Report"}}],
            "settings": {"enableAutoRecovery": True},
        },
    )
    write_json(
        REPORT_DIR / "definition.pbir",
        {
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definitionProperties/2.0.0/schema.json",
            "version": "4.0",
            "datasetReference": {"byPath": {"path": f"../{REPORT_NAME}.SemanticModel"}},
        },
    )
    write_json(
        REPORT_DIR / ".platform",
        {
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/gitIntegration/platformProperties/2.0.0/schema.json",
            "metadata": {
                "type": "Report",
                "displayName": "Sales Performance Dashboard",
                "description": "Executive, customer, product and regional performance report.",
            },
            "config": {
                "version": "2.0",
                "logicalId": "1e6fa58d-b378-47c2-b29e-4fb4e52f7fa2",
            },
        },
    )
    write_json(
        DEFINITION_DIR / "version.json",
        {
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/versionMetadata/1.0.0/schema.json",
            "version": "2.0.0",
        },
    )

    theme = {
        "name": THEME_FILE,
        "dataColors": [
            "#2F6BFF",
            "#0F8B8D",
            "#F59E0B",
            "#7C3AED",
            "#D64550",
            "#64748B",
            "#38A3A5",
            "#8B5CF6",
        ],
        "background": "#F5F7FA",
        "foreground": "#172033",
        "tableAccent": "#0F8B8D",
        "good": "#16803A",
        "neutral": "#F59E0B",
        "bad": "#D64550",
        "maximum": "#12304A",
        "center": "#667085",
        "minimum": "#E8EEF5",
        "null": "#C7CED8",
        "textClasses": {
            "callout": {"fontFace": "Segoe UI Semibold", "fontSize": 28, "color": "#172033"},
            "title": {"fontFace": "Segoe UI Semibold", "fontSize": 12, "color": "#172033"},
            "header": {"fontFace": "Segoe UI Semibold", "fontSize": 12, "color": "#172033"},
            "label": {"fontFace": "Segoe UI", "fontSize": 10, "color": "#667085"},
        },
    }
    theme_path = REPORT_DIR / "StaticResources" / "RegisteredResources" / THEME_FILE
    write_json(theme_path, theme)
    write_json(
        DEFINITION_DIR / "report.json",
        {
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/report/3.3.0/schema.json",
            "themeCollection": {
                "customTheme": {
                    "name": THEME_FILE,
                    "reportVersionAtImport": {
                        "visual": "2.6.0",
                        "report": "3.1.0",
                        "page": "2.3.0",
                    },
                    "type": "RegisteredResources",
                }
            },
            "resourcePackages": [
                {
                    "name": "RegisteredResources",
                    "type": "RegisteredResources",
                    "items": [
                        {
                            "name": THEME_FILE,
                            "path": THEME_FILE,
                            "type": "CustomTheme",
                        }
                    ],
                }
            ],
        },
    )

    page_specs: list[tuple[str, str, list[dict[str, Any]]]] = []

    executive = page_header(
        "executive",
        "Executive Overview",
        "Revenue, profit, orders and monthly performance",
    )
    executive += page_slicers(
        "executive",
        [
            ("Date Range", "Date", "Date", "Between"),
            ("Region", "Customers", "Region", "Dropdown"),
            ("Channel", "Channels", "Channel", "Dropdown"),
            ("Category", "Products", "Category", "Dropdown"),
        ],
    )
    executive += [
        card("executive-kpis", ["Net Revenue", "Revenue Orders", "Gross Profit after adjustments", "Average Order Value"], 24, 200, 1392, 136, 7),
        chart("Monthly Sales Trend", "lineChart", "Date", "Month Start", ["Net Revenue", "Net Revenue PY"], 24, 352, 784, 434, 8),
        chart("Revenue by Channel", "clusteredBarChart", "Channels", "Channel", ["Net Revenue"], 824, 352, 592, 209, 9),
        chart("Profit by Category", "clusteredBarChart", "Products", "Category", ["Gross Profit after adjustments"], 824, 577, 592, 209, 10),
    ]
    page_specs.append(("Executive Overview", "executive", executive))

    customer = page_header(
        "customer",
        "Customer Overview",
        "Customer growth, mix, segments and leading customers",
    )
    customer += page_slicers(
        "customer",
        [
            ("Date Range", "Date", "Date", "Between"),
            ("Region", "Customers", "Region", "Dropdown"),
            ("Channel", "Channels", "Channel", "Dropdown"),
            ("Customer Segment", "Customers", "Customer Segment", "Dropdown"),
        ],
    )
    customer += [
        card("customer-kpis", ["Purchasing Customers", "Customer Growth %", "New Customers", "Returning Customers"], 24, 200, 1392, 136, 7),
        chart("Customer Growth Trend", "lineChart", "Date", "Month Start", ["Purchasing Customers", "Purchasing Customers PY"], 24, 352, 784, 260, 8),
        chart("New vs Returning Customers", "columnChart", "Date", "Month Start", ["New Customers", "Returning Customers"], 824, 352, 592, 260, 9),
        chart("Customers by Segment", "clusteredBarChart", "Customers", "Customer Segment", ["Purchasing Customers"], 24, 628, 680, 158, 10),
        chart("Top Customers by Revenue", "clusteredBarChart", "Customers", "Customer Name", ["Customer Revenue"], 720, 628, 696, 158, 11),
    ]
    page_specs.append(("Customer Overview", "customer", customer))

    retention = page_header(
        "retention",
        "Retention & Churn",
        "Point-in-time churn status and cohort retention",
    )
    retention += page_slicers(
        "retention",
        [
            ("Date Range", "Date", "Date", "Between"),
            ("Region", "Customers", "Region", "Dropdown"),
            ("RFM Segment", "Customers", "RFM Segment", "Dropdown"),
            ("Churn Status", "Customers", "Churn Status", "Dropdown"),
        ],
    )
    retention += [
        card("retention-kpis", ["90-Day Retention Rate", "Repeat Purchase Rate", "90-Day Churn Rate", "Churned Customers 90-Day"], 24, 200, 1392, 136, 7),
        chart("Cohort Retention Curve", "lineChart", "CohortRetention", "Months Since First Purchase", ["Cohort Retention %"], 24, 352, 800, 434, 8),
        chart("Churn by Customer Segment", "clusteredBarChart", "Customers", "Customer Segment", ["90-Day Churn Rate"], 840, 352, 576, 209, 9),
        chart("Churned Customers by RFM Segment", "clusteredBarChart", "Customers", "RFM Segment", ["Churned Customers 90-Day"], 840, 577, 576, 209, 10),
    ]
    page_specs.append(("Retention & Churn", "retention", retention))

    product = page_header(
        "product",
        "Product Performance",
        "Product and category revenue, profit and volume",
    )
    product += page_slicers(
        "product",
        [
            ("Date Range", "Date", "Date", "Between"),
            ("Category", "Products", "Category", "Dropdown"),
            ("Brand", "Products", "Brand", "Dropdown"),
            ("Channel", "Channels", "Channel", "Dropdown"),
        ],
    )
    product += [
        card("product-kpis", ["Revenue Before Refunds", "Gross Profit after adjustments", "Gross Margin %", "Units Sold", "Selling Products"], 24, 200, 1392, 136, 7),
        chart("Top Products by Revenue", "clusteredBarChart", "Products", "Product Name", ["Revenue Before Refunds"], 24, 352, 680, 434, 8),
        chart("Category Sales - Current vs Prior Year", "clusteredBarChart", "Products", "Category", ["Revenue Before Refunds", "Revenue Before Refunds PY"], 720, 352, 696, 209, 9),
        chart("Category Profit", "clusteredBarChart", "Products", "Category", ["Gross Profit after adjustments"], 720, 577, 696, 209, 10),
    ]
    page_specs.append(("Product Performance", "product", product))

    regional = page_header(
        "regional",
        "Regional Performance",
        "Customer-address geography: revenue, profit and state performance",
    )
    regional += page_slicers(
        "regional",
        [
            ("Date Range", "Date", "Date", "Between"),
            ("Region", "Customers", "Region", "Dropdown"),
            ("State", "Customers", "State", "Dropdown"),
            ("Channel", "Channels", "Channel", "Dropdown"),
        ],
    )
    regional += [
        card("regional-kpis", ["Net Revenue", "Gross Profit after adjustments", "Gross Margin %", "Revenue Orders", "Geographic Customers"], 24, 200, 1392, 136, 7),
        azure_map("Revenue by State", 24, 352, 800, 434, 8),
        chart("Regional Revenue", "clusteredBarChart", "Customers", "Region", ["Net Revenue"], 840, 352, 576, 132, 9),
        chart("Regional Profit", "clusteredBarChart", "Customers", "Region", ["Gross Profit after adjustments"], 840, 500, 576, 132, 10),
        chart("State Performance", "clusteredBarChart", "Customers", "State", ["Net Revenue"], 840, 648, 576, 138, 11),
    ]
    page_specs.append(("Regional Performance", "regional", regional))

    page_order: list[str] = []
    for display_name, page_key, visuals in page_specs:
        page_id = stable_id(f"page-{page_key}")
        page_order.append(page_id)
        page_dir = PAGES_DIR / page_id
        write_json(
            page_dir / "page.json",
            {
                "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/page/2.1.0/schema.json",
                "name": page_id,
                "displayName": display_name,
                "displayOption": "FitToPage",
                "height": 810,
                "width": 1440,
                "objects": {
                    "background": [
                        {
                            "properties": {
                                "color": solid_color("#F5F7FA"),
                                "transparency": lit_number(0),
                            }
                        }
                    ],
                    "outspace": [
                        {
                            "properties": {
                                "color": solid_color("#E8EEF5"),
                                "transparency": lit_number(0),
                            }
                        }
                    ],
                },
            },
        )
        for visual in visuals:
            visual_id = visual["name"]
            write_json(page_dir / "visuals" / visual_id / "visual.json", visual)

    write_json(
        PAGES_DIR / "pages.json",
        {
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/pagesMetadata/1.0.0/schema.json",
            "pageOrder": page_order,
            "activePageName": page_order[0],
        },
    )

    unknown_measures: set[str] = set()
    for visual_path in PAGES_DIR.rglob("visual.json"):
        content = json.loads(visual_path.read_text(encoding="utf-8"))
        serialized = json.dumps(content)
        for marker in (f'"Entity": "{MEASURES_TABLE}", "Property": "',):
            start = 0
            while True:
                index = serialized.find(marker, start)
                if index < 0:
                    break
                value_start = index + len(marker)
                value_end = serialized.find('"', value_start)
                name = serialized[value_start:value_end]
                if name not in measures:
                    unknown_measures.add(name)
                start = value_end + 1
    if unknown_measures:
        raise ValueError(f"Visuals reference undefined measures: {sorted(unknown_measures)}")


def validate_project() -> dict[str, int]:
    required = [
        PROJECT / f"{REPORT_NAME}.pbip",
        REPORT_DIR / "definition.pbir",
        MODEL_DIR / "definition.pbism",
        REPORT_DIR / ".platform",
        MODEL_DIR / ".platform",
        DEFINITION_DIR / "report.json",
        DEFINITION_DIR / "version.json",
        PAGES_DIR / "pages.json",
        MODEL_DIR / "definition" / "model.tmdl",
        MODEL_DIR / "definition" / "relationships.tmdl",
    ]
    missing = [str(path) for path in required if not path.is_file()]
    if missing:
        raise FileNotFoundError(f"Missing PBIP files: {missing}")

    for json_path in PROJECT.rglob("*.json"):
        json.loads(json_path.read_text(encoding="utf-8"))
    json.loads((PROJECT / f"{REPORT_NAME}.pbip").read_text(encoding="utf-8"))
    json.loads((REPORT_DIR / "definition.pbir").read_text(encoding="utf-8"))
    json.loads((MODEL_DIR / "definition.pbism").read_text(encoding="utf-8"))

    pages = json.loads((PAGES_DIR / "pages.json").read_text(encoding="utf-8"))
    if len(pages["pageOrder"]) != 5:
        raise ValueError("Expected five report pages")

    type_counts: dict[str, int] = {}
    for visual_path in PAGES_DIR.rglob("visual.json"):
        visual = json.loads(visual_path.read_text(encoding="utf-8"))
        visual_id = visual["name"]
        if len(visual_id) != 20 or any(character not in "0123456789abcdef" for character in visual_id):
            raise ValueError(f"Invalid visual ID: {visual_id}")
        pos = visual["position"]
        if pos["x"] < 0 or pos["y"] < 0 or pos["x"] + pos["width"] > 1440 or pos["y"] + pos["height"] > 810:
            raise ValueError(f"Visual outside page bounds: {visual_path}")
        visual_type = visual["visual"]["visualType"]
        type_counts[visual_type] = type_counts.get(visual_type, 0) + 1

    if type_counts.get("azureMap", 0) != 1:
        raise ValueError("Regional page must contain exactly one Azure Maps visual")
    if type_counts.get("cardVisual", 0) != 5:
        raise ValueError("Each page must contain one KPI card visual")
    if type_counts.get("slicer", 0) != 20:
        raise ValueError("Each page must contain four slicers")
    return type_counts


def write_readme(counts: dict[str, int], visual_counts: dict[str, int]) -> None:
    lines = [
        "# Sales Performance Power BI Project",
        "",
        "This folder contains an actual Power BI Project (PBIP), including the report definition and semantic model.",
        "",
        "## Open the report",
        "",
        "1. Install a recent Power BI Desktop version with Power BI Project support.",
        "2. Double-click `SalesPerformance.pbip`.",
        "3. Select **Refresh** if Power BI Desktop does not refresh the imported CSV extracts automatically.",
        "",
        "The semantic model uses absolute CSV paths generated for the current workspace. If the repository is moved, rebuild the project:",
        "",
        "```powershell",
        "python python/build_powerbi_project.py",
        "```",
        "",
        "## Implemented pages",
        "",
        "- Executive Overview",
        "- Customer Overview",
        "- Retention & Churn",
        "- Product Performance",
        "- Regional Performance",
        "",
        "## Generated model rows",
        "",
    ]
    lines.extend(f"- {name}: {value:,}" for name, value in counts.items())
    lines.extend(["", "## Generated visuals", ""])
    lines.extend(f"- {name}: {value}" for name, value in sorted(visual_counts.items()))
    lines.extend(
        [
            "",
            "## Verification boundary",
            "",
            "The project builder validates JSON syntax, page/visual IDs, visual bounds, required files, measure bindings, page count, slicer count, KPI cards, and the Azure Maps visual. Final rendering and data refresh must be verified in Power BI Desktop.",
        ]
    )
    write_text(PROJECT / "README.md", "\n".join(lines))


def main() -> None:
    counts = build_extracts()
    measures = build_semantic_model()
    build_report(measures)
    visual_counts = validate_project()
    write_readme(counts, visual_counts)
    print(f"Built: {PROJECT / (REPORT_NAME + '.pbip')}")
    print("Pages: 5")
    print(f"Visuals: {sum(visual_counts.values())}")
    print("Extract rows:")
    for name, value in counts.items():
        print(f"  {name}: {value:,}")


if __name__ == "__main__":
    main()
