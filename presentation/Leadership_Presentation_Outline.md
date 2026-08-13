# Leadership Presentation Outline

## Sales Performance & Revenue Analytics Dashboard

**Audience:** Executive leadership team  
**Purpose:** Align leadership on current performance, priority risks, and decisions required to improve second-half growth and profitability.  
**Recommended length:** 11 slides

---

## Slide 1 — Sales Performance Analytics: Leadership Review

**Key message:** Profitability improved, but sales momentum and customer retention require immediate attention.

- Subtitle: January-June 2025 performance review
- Presenter, date, and business unit
- Minimal cover visual: dashboard or abstract revenue trend image

## Slide 2 — Manual, fragmented reporting limits timely decisions

**Key message:** The business needs one trusted view of revenue, profit, customers, products, channels, and regions.

- Multiple channels and source systems create fragmented reporting.
- Manual reporting delays insight and increases reconciliation effort.
- Inconsistent KPI definitions reduce confidence in decision-making.
- Limited visibility delays response to revenue dips, refunds, and churn.

**Suggested visual:** Current-state process diagram: source data → manual consolidation → delayed decision.

## Slide 3 — The project objective is a governed self-service analytics foundation

**Key message:** The solution standardizes commercial KPIs and enables leadership to identify performance drivers quickly.

- Create a common model for sales, refunds, products, customers, channels, and geography.
- Standardize Gross Revenue, Net Revenue, Profit, Margin, Orders, and AOV.
- Deliver interactive leadership and operational views.
- Reduce dependence on ad-hoc spreadsheet reporting.

**Suggested visual:** Four outcome pillars: visibility, consistency, self-service, action.

## Slide 4 — The dataset combines transactional and customer-performance data

**Key message:** The model integrates 2023–2025 sales data with product, customer, return, and retention outputs.

- Sales and order-line transactions
- Products, categories, cost, and stock attributes
- Customers, segments, RFM, and churn snapshot data
- Processed refunds and cohort-retention data
- Reporting period: January 2023 through June 2025

**Suggested visual:** Simplified star schema with Fact Sales and Fact Refunds at the center.

## Slide 5 — Data preparation created a reliable reporting layer

**Key message:** Data was cleaned, standardized, and transformed into dashboard-ready facts and dimensions.

- Standardized types, IDs, statuses, dates, monetary fields, and categories.
- Limited revenue measures to Completed and Shipped orders.
- Allocated order-level discounts to sales lines.
- Built Date, Customer, Product, and Channel dimensions.
- Flagged source-data risks: duplicate orders, unmatched customers, missing COGS, and incomplete pricing.

**Suggested visual:** Data pipeline: raw data → cleaning → model → Power BI.

## Slide 6 — Core KPI performance improved, but growth remains modest

**Key message:** Profit grew faster than revenue, while customer and order growth remained nearly flat.

| KPI | Jan-Jun 2025 | YoY change |
|---|---:|---:|
| Net Revenue | $8.64M | +1.6% |
| Gross Profit | $3.80M | +3.2% |
| Gross Margin | 44.0% | +0.7 pp |
| Revenue Orders | 7,696 | +0.8% |
| Average Order Value | $1,185 | +0.3% |
| Purchasing Customers | 3,525 | +0.3% |

**Suggested visual:** KPI strip with a small revenue/profit comparison chart.

## Slide 7 — The Power BI dashboard makes performance drivers actionable

**Key message:** Five connected report pages support leadership, customer, product, and geographic decisions.

- Executive Overview: KPIs, monthly trend, channel, and category drivers
- Customer Overview: customer growth, new versus returning, segments, and top customers
- Retention & Churn: churn risk and cohort retention
- Product Performance: top products, category revenue, and profit
- Regional Performance: regional rankings, state performance, and Azure Maps

**Suggested visual:** One dashboard screenshot or five labeled page thumbnails.

## Slide 8 — Q2 momentum softened despite stronger profitability

**Key message:** Revenue declined for three consecutive months from April through June, requiring a near-term recovery plan.

- January net revenue: $1.62M
- June net revenue: $1.32M
- March was the last strong recovery month at $1.58M
- Margin improvement was supported by a year-over-year reduction in processed refunds

**Suggested visual:** Monthly Net Revenue line chart with January, March, and June callouts.

## Slide 9 — Growth is concentrated in Online and a small number of categories

**Key message:** Online, Electronics, and Home & Kitchen are the largest commercial levers, while Clothing has the strongest margin.

- Online contributes 45.6% of gross revenue.
- Electronics and Home & Kitchen contribute approximately 70% of gross revenue.
- Clothing delivers the strongest pre-adjustment margin at 50.1%.
- Books & Media has the weakest pre-adjustment margin at 43.1%.

**Suggested visual:** Channel revenue bar plus category revenue-versus-margin scatter or ranked bars.

## Slide 10 — Retention and data quality are the principal risks

**Key message:** Churn, geographic data gaps, and inconsistent financial logic must be managed before scaling decisions.

- 1,869 of 4,506 evaluated customers are classified as churned: 41.5% 90-day churn.
- Customer growth is flat, increasing dependency on existing buyers.
- Customer-geography reporting does not capture all revenue because of guest or unmatched customer records.
- Refund allocation and KPI definitions need Finance-approved consistency at product and regional levels.

**Suggested visual:** Risk heatmap with business impact and mitigation owner.

## Slide 11 — Leadership action: protect margin, recover revenue, and strengthen data governance

**Key message:** The next 90 days should focus on commercial recovery, high-value retention, refund reduction, and KPI governance.

1. Approve a 60-day revenue recovery plan for declining Q2 momentum.
2. Fund targeted win-back journeys for high-value at-risk and churned customers.
3. Establish category discount guardrails to protect Electronics and Home & Kitchen margin.
4. Assign root-cause ownership for April-May refund increases.
5. Require Finance and Data owners to sign off on KPI and geographic-reconciliation rules.
6. Complete Power BI Desktop UAT, refresh testing, and production release controls.

**Suggested visual:** 90-day action roadmap with owners: Commercial, Customer, Operations, Finance, Data & BI.

---

## Optional speaker notes

- Keep the leadership discussion focused on decisions, not technical implementation detail.
- Use the live Power BI dashboard for drill-down questions after Slide 7.
- Close by seeking explicit approval for the 90-day action plan and production-readiness work.

## Supporting sources

- `docs/Final_Project_Report.md`
- `dashboard/powerbi/SalesPerformance.pbip`
- `dashboard/powerbi/README.md`
- `dashboard/Executive_Dashboard_Specification.md`
