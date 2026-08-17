# KPI definitions and reconciliation controls

## Canonical financial logic

| KPI | Definition | Control |
| --- | --- | --- |
| Gross Revenue | Revenue from completed and shipped sales lines | Reconcile to qualifying order-line total. |
| Order Discounts | Qualifying order-level discounts allocated to sales lines | Reconcile allocated discounts to qualifying order discount total. |
| Processed Refunds | Refunds with status `Processed` | Reconcile to the returns fact by refund status. |
| Net Revenue | Gross Revenue − Order Discounts − Processed Refunds | Reconcile to the executive KPI before publication. |
| Gross Profit after adjustments | Gross Profit before adjustments − Order Discounts − Processed Refunds | Confirm product costs are present for each revenue line. |
| Average Order Value | Revenue Before Refunds ÷ Revenue Orders | Use only completed and shipped orders. |

## Required release reconciliations

- Confirm qualifying order counts equal `Revenue Orders` in Power BI.
- Confirm allocated discounts equal the source order-level discount total.
- Confirm processed refunds are evaluated by the agreed reporting-date policy.
- Compare all-region revenue with total revenue; disclose guest/unmatched-customer revenue separately.
- Obtain Finance approval before using figures for targets, incentives, or external reporting.

## Metric ownership

| Area | Owner | Approval required |
| --- | --- | --- |
| Financial KPIs | Finance and BI | Finance sign-off |
| Customer/churn KPIs | Customer Analytics | Definition owner sign-off |
| Geography | Sales Operations and Data Steward | Customer mapping review |
