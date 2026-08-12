# Final Project Report

## Sales Performance & Revenue Analytics Dashboard

**Project type:** Business Intelligence and Analytics  
**Reporting platform:** Power BI Project (PBIP)  
**Data period:** January 2023 to June 2025  
**Latest management view:** January-June 2025 compared with January-June 2024

---

## 1. Executive Summary

This project delivers a governed sales-performance analytics solution that turns transaction, customer, product, return, and channel data into a reusable Power BI reporting model. The completed solution includes a validated Power BI Project with five business-facing pages: Executive Overview, Customer Overview, Retention & Churn, Product Performance, and Regional Performance.

The January-June 2025 management view shows **$8.64M in net revenue**, **$3.80M in gross profit**, and a **44.0% gross margin**. Net revenue grew **1.6% year over year**, while gross profit grew **3.2%**, demonstrating an improvement in commercial quality. However, revenue declined for three consecutive months from April through June, customer growth remained largely flat, and the 90-day churn snapshot was **41.5%**. These findings make retention, refund reduction, and sales-momentum recovery the immediate priorities.

The report definition was validated with Microsoft’s Power BI report validator with **zero errors and zero warnings**. Final visual refresh and rendering should be completed in Power BI Desktop before production publication.

---

## 2. Business Problem

The business needed a single source of truth for sales performance. Previously, sales reporting required manual consolidation across channels and operational data sets, creating delayed insight, inconsistent KPI definitions, and limited self-service analysis.

The solution addresses the following needs:

- Provide leadership with a concise view of revenue, profit, margin, orders, and average order value.
- Identify performance drivers by channel, product, category, customer segment, region, and state.
- Monitor customer acquisition, returning behavior, retention, and churn.
- Quantify the impact of discounts and processed refunds on net revenue and profitability.
- Replace static reporting with interactive filters, drillable visuals, and repeatable calculations.

---

## 3. Methodology

The project followed a structured analytics workflow:

1. **Profile source data** to understand entity coverage, data quality, and relationship integrity.
2. **Clean and transform data** through Python and SQL processes.
3. **Build an analytical model** using fact tables for sales and refunds, with Date, Customer, Product, and Channel dimensions.
4. **Define standardized KPIs** for gross revenue, discounts, refunds, net revenue, gross profit, margin, orders, units, AOV, customer growth, retention, and churn.
5. **Develop Power BI pages** aligned to executive, customer, product, and regional decision requirements.
6. **Validate the report definition** for structural quality, visual bounds, bindings, and report metadata.
7. **Translate KPI results into executive recommendations** focused on growth, profitability, customer retention, and data governance.

### KPI policy

Revenue measures include only **Completed** and **Shipped** orders. Net Revenue is calculated as:

> Gross Revenue − Order Discounts − Processed Refunds

Gross Profit after adjustments is calculated as:

> Gross Revenue − COGS − Order Discounts − Processed Refunds

---

## 4. Data Cleaning and Preparation

The project uses a SQLite analytical database and processed CSV extracts. Key preparation activities included:

- Standardizing data types for dates, identifiers, revenue, costs, quantities, discounts, and refunds.
- Filtering qualifying revenue to Completed and Shipped orders.
- Allocating order-level discounts across order lines for consistent product-level reporting.
- Creating a contiguous Date dimension from source order and return dates.
- Joining product costs to sales lines to calculate COGS and gross profit.
- Joining customer attributes with RFM segmentation and churn outputs.
- Handling missing customer references as a `GUEST` member in the PBIP model, preserving financial totals while making non-geographic sales visible.
- Creating dashboard-ready extracts for Fact Sales, Fact Refunds, Customers, Products, Channels, Date, and Cohort Retention.

### Data-quality considerations

The data profiling documentation identifies duplicate orders, orphan customer references, duplicate customer emails, and a small number of missing cost/price values as source-data risks. The dashboard model preserves these issues for auditability; a production deployment should enforce source-level deduplication, customer mapping, and COGS completion before financial sign-off.

---

## 5. Analysis and KPI Results

### January-June 2025 performance

| KPI | 2025 YTD | 2024 YTD | Change |
|---|---:|---:|---:|
| Net Revenue | $8.64M | $8.50M | +1.6% |
| Gross Profit | $3.80M | $3.68M | +3.2% |
| Gross Margin | 44.0% | 43.3% | +0.7 pp |
| Revenue Orders | 7,696 | 7,636 | +0.8% |
| Units Sold | 30,825 | 30,596 | +0.7% |
| Average Order Value | $1,185 | $1,181 | +0.3% |
| Purchasing Customers | 3,525 | 3,514 | +0.3% |

### Channel performance

| Channel | Gross Revenue | Share of Gross Revenue | Orders |
|---|---:|---:|---:|
| Online | $4.19M | 45.6% | 3,515 |
| In-Store | $2.78M | 30.2% | 2,288 |
| Marketplace | $2.22M | 24.2% | 1,893 |

### Category performance

| Category | Gross Revenue | Pre-adjustment Margin |
|---|---:|---:|
| Electronics | $3.82M | 47.5% |
| Home & Kitchen | $2.62M | 46.3% |
| Sports & Outdoors | $1.10M | 48.3% |
| Clothing | $0.76M | 50.1% |
| Books & Media | $0.19M | 43.1% |

---

## 6. Dashboard Solution

The implemented Power BI Project is available at [SalesPerformance.pbip](</C:/Users/abhig/Desktop/Jaswanth project/Sales-Performance-Revenue-Analytics-Dashboard/dashboard/powerbi/SalesPerformance.pbip>).

### Implemented pages

| Page | Business purpose | Primary visuals |
|---|---|---|
| Executive Overview | Monitor headline performance and drivers | KPI card, monthly line trend, channel bar, category-profit bar |
| Customer Overview | Monitor customer growth, mix, and value | KPI card, customer trend, new vs returning column, segment and customer rankings |
| Retention & Churn | Monitor customer loyalty risk | KPI card, cohort retention curve, churn segment rankings |
| Product Performance | Identify category and product drivers | KPI card, product ranking, category current/prior comparison, category profit |
| Regional Performance | Compare customer-address geography | KPI card, Azure Maps, region revenue/profit bars, state ranking |

The project contains 52 visuals, 20 slicers, five KPI-card groups, an Azure Maps visual, and an eight-table semantic model. The report definition passed Microsoft validation with zero errors and zero warnings.

---

## 7. Key Findings

- **Profit quality improved.** Gross profit grew faster than net revenue, and margin expanded by 0.7 percentage points to 44.0%.
- **Revenue momentum weakened during Q2.** Net revenue fell from $1.62M in January to $1.32M in June, with declines in April, May, and June.
- **Online is the largest growth lever.** Online represents 45.6% of gross revenue and 45.7% of qualifying orders.
- **Revenue concentration is material.** Electronics and Home & Kitchen account for approximately 70% of gross revenue.
- **Clothing is the strongest margin category.** Its pre-adjustment margin is 50.1%, above the portfolio average.
- **Customer growth is flat.** Purchasing customers increased by only 0.3% year over year.
- **Churn requires action.** The customer churn snapshot identifies 1,869 churned customers from 4,506 evaluated customers, a 41.5% 90-day churn rate.
- **Refund reduction supported earnings.** Processed refunds declined by approximately $36.9K year over year, helping margin expansion.

---

## 8. Recommendations

### Revenue and profitability

1. Launch a targeted second-half recovery plan focused on conversion, availability, and channel performance to reverse the three-month revenue decline.
2. Protect the current margin improvement through category-level discount guardrails, especially in Electronics and Home & Kitchen.
3. Expand Clothing through cross-sell bundles and targeted placements because it delivers the strongest category margin.

### Customer retention

4. Create a high-value customer win-back program triggered at 60, 75, and 90 days since the last purchase.
5. Use RFM segments to prioritize outreach to high-value at-risk and churned customers before broad promotional activity.
6. Track customer acquisition and retention together so growth does not rely only on existing-customer activity.

### Returns and operational improvement

7. Investigate the April-May refund increase by product, channel, and return reason; assign corrective actions to product, fulfilment, and customer-service teams.
8. Add refund rate and refund value to the monthly executive operating review.

### Data governance

9. Reconcile the customer-geography gap before using region or state results for targets, incentives, or territory decisions.
10. Standardize published KPI logic for refunds, customer eligibility, and qualifying order statuses, then obtain Finance sign-off.
11. Implement automated quality checks for duplicate orders, orphan customer references, missing COGS, and missing order-line prices.

---

## 9. Conclusion

The project has established a reusable analytics foundation and an implemented, validated Power BI Project for sales performance management. The reporting solution makes revenue, profit, product, customer, retention, and regional performance accessible through a common model and consistent KPI definitions.

The immediate business priority is to convert improved margin quality into sustainable growth. This requires reversing the Q2 sales slowdown, reducing churn, protecting profitable categories, and resolving the remaining data-governance risks before production publication. Once final Power BI Desktop refresh and visual QA are complete, the dashboard can support executive reviews, operational decision-making, and future predictive analytics initiatives.

---

## Appendix: Project Deliverables

- [Power BI Project README](</C:/Users/abhig/Desktop/Jaswanth project/Sales-Performance-Revenue-Analytics-Dashboard/dashboard/powerbi/README.md>)
- [Executive Dashboard Specification](</C:/Users/abhig/Desktop/Jaswanth project/Sales-Performance-Revenue-Analytics-Dashboard/dashboard/Executive_Dashboard_Specification.md>)
- [Customer Insights Specification](</C:/Users/abhig/Desktop/Jaswanth project/Sales-Performance-Revenue-Analytics-Dashboard/dashboard/Customer_Insights_Dashboard_Specification.md>)
- [Product and Regional Specification](</C:/Users/abhig/Desktop/Jaswanth project/Sales-Performance-Revenue-Analytics-Dashboard/dashboard/Product_Regional_Performance_Dashboard_Specification.md>)
- [PBIP Builder](</C:/Users/abhig/Desktop/Jaswanth project/Sales-Performance-Revenue-Analytics-Dashboard/python/build_powerbi_project.py>)
