-- ============================================================================
-- REGIONAL & GEOGRAPHIC ANALYTICS
-- Sales Performance & Revenue Analytics Dashboard
-- ============================================================================
-- Author     : JaswanthRamN
-- Created    : 2026-07-27
-- Description: Geographic performance queries covering revenue, orders,
--              customers, and growth at region/state/city levels.
--
-- Geography Source: Customer address (region, state, city) linked via
--                   orders.customer_id → customers.customer_id.
-- Revenue Filter:   Only 'Completed' and 'Shipped' orders.
-- ============================================================================


-- ============================================================================
-- 1. REVENUE BY REGION
-- ============================================================================
-- Total and per-order revenue broken down by the 5 geographic regions.
-- Includes revenue share % and average order value per region.
-- Excludes orders without a linked customer (guest checkouts).
-- ============================================================================

SELECT
    c.region,
    COUNT(DISTINCT o.order_id)                                  AS total_orders,
    COUNT(DISTINCT o.customer_id)                               AS unique_customers,
    ROUND(SUM(oi.line_total), 2)                                AS gross_revenue,
    ROUND(SUM(oi.line_total) * 100.0 / SUM(SUM(oi.line_total)) OVER (), 2)
                                                                AS revenue_share_pct,
    ROUND(SUM(oi.line_total) / COUNT(DISTINCT o.order_id), 2)  AS avg_order_value,
    ROUND(SUM(oi.line_total) / COUNT(DISTINCT o.customer_id), 2)
                                                                AS revenue_per_customer
FROM orders o
JOIN customers c   ON c.customer_id = o.customer_id
JOIN order_items oi ON oi.order_id = o.order_id
WHERE o.order_status IN ('Completed', 'Shipped')
GROUP BY c.region
ORDER BY gross_revenue DESC;


-- ============================================================================
-- 2. ORDERS BY REGION
-- ============================================================================
-- Order volume, status distribution, and operational metrics by region.
-- Uses conditional aggregation to show completion and cancellation rates
-- in a single pass without subqueries.
-- ============================================================================

SELECT
    c.region,
    COUNT(DISTINCT o.order_id)                                  AS total_orders,
    SUM(CASE WHEN o.order_status = 'Completed' THEN 1 ELSE 0 END) AS completed,
    SUM(CASE WHEN o.order_status = 'Shipped'   THEN 1 ELSE 0 END) AS shipped,
    SUM(CASE WHEN o.order_status = 'Cancelled' THEN 1 ELSE 0 END) AS cancelled,
    SUM(CASE WHEN o.order_status = 'Returned'  THEN 1 ELSE 0 END) AS returned,
    ROUND(
        SUM(CASE WHEN o.order_status IN ('Completed','Shipped') THEN 1 ELSE 0 END)
        * 100.0 / COUNT(DISTINCT o.order_id), 2
    )                                                           AS fulfillment_rate_pct,
    ROUND(
        SUM(CASE WHEN o.order_status = 'Cancelled' THEN 1 ELSE 0 END)
        * 100.0 / COUNT(DISTINCT o.order_id), 2
    )                                                           AS cancellation_rate_pct
FROM orders o
JOIN customers c ON c.customer_id = o.customer_id
GROUP BY c.region
ORDER BY total_orders DESC;


-- ============================================================================
-- 3. CUSTOMERS BY REGION
-- ============================================================================
-- Customer base analysis per region including activity rate, segment mix,
-- and average lifetime order count. Identifies which regions have the
-- healthiest customer bases vs. those needing acquisition efforts.
-- ============================================================================

SELECT
    c.region,
    COUNT(DISTINCT c.customer_id)                               AS total_customers,
    SUM(CASE WHEN c.is_active = 1 THEN 1 ELSE 0 END)          AS active_customers,
    ROUND(
        SUM(CASE WHEN c.is_active = 1 THEN 1 ELSE 0 END) * 100.0
        / COUNT(DISTINCT c.customer_id), 2
    )                                                           AS active_rate_pct,
    SUM(CASE WHEN c.customer_segment = 'VIP' THEN 1 ELSE 0 END)     AS vip_count,
    SUM(CASE WHEN c.customer_segment = 'Premium' THEN 1 ELSE 0 END) AS premium_count,
    SUM(CASE WHEN c.customer_segment = 'Regular' THEN 1 ELSE 0 END) AS regular_count,
    SUM(CASE WHEN c.customer_segment = 'New' THEN 1 ELSE 0 END)     AS new_count,
    ROUND(co.total_orders * 1.0 / COUNT(DISTINCT c.customer_id), 2) AS avg_orders_per_customer
FROM customers c
LEFT JOIN (
    SELECT c2.region, COUNT(*) AS total_orders
    FROM orders o
    JOIN customers c2 ON c2.customer_id = o.customer_id
    GROUP BY c2.region
) co ON co.region = c.region
GROUP BY c.region, co.total_orders
ORDER BY total_customers DESC;


-- ============================================================================
-- 4. TOP STATES (by Revenue)
-- ============================================================================
-- Ranks all states by total revenue. Shows the geographic concentration
-- of sales — useful for territory planning and resource allocation.
-- Includes rank within region for regional manager context.
-- ============================================================================

SELECT
    c.state,
    c.region,
    COUNT(DISTINCT o.order_id)                                  AS total_orders,
    COUNT(DISTINCT o.customer_id)                               AS unique_customers,
    ROUND(SUM(oi.line_total), 2)                                AS state_revenue,
    ROUND(SUM(oi.line_total) / COUNT(DISTINCT o.order_id), 2)  AS avg_order_value,
    RANK() OVER (ORDER BY SUM(oi.line_total) DESC)             AS overall_rank,
    RANK() OVER (
        PARTITION BY c.region ORDER BY SUM(oi.line_total) DESC
    )                                                           AS rank_in_region
FROM orders o
JOIN customers c    ON c.customer_id = o.customer_id
JOIN order_items oi ON oi.order_id = o.order_id
WHERE o.order_status IN ('Completed', 'Shipped')
GROUP BY c.state, c.region
ORDER BY state_revenue DESC
LIMIT 20;


-- ============================================================================
-- 5. TOP CITIES (by Revenue)
-- ============================================================================
-- Drill-down to city level for the top 20 revenue-generating cities.
-- Useful for store placement decisions and local marketing campaigns.
-- ============================================================================

SELECT
    c.city,
    c.state,
    c.region,
    COUNT(DISTINCT o.order_id)                                  AS total_orders,
    COUNT(DISTINCT o.customer_id)                               AS unique_customers,
    ROUND(SUM(oi.line_total), 2)                                AS city_revenue,
    ROUND(SUM(oi.line_total) / COUNT(DISTINCT o.order_id), 2)  AS avg_order_value,
    RANK() OVER (ORDER BY SUM(oi.line_total) DESC)             AS city_rank
FROM orders o
JOIN customers c    ON c.customer_id = o.customer_id
JOIN order_items oi ON oi.order_id = o.order_id
WHERE o.order_status IN ('Completed', 'Shipped')
GROUP BY c.city, c.state, c.region
ORDER BY city_revenue DESC
LIMIT 20;


-- ============================================================================
-- 6. REGIONAL GROWTH (Year-over-Year by Region)
-- ============================================================================
-- Compares 2023 vs 2024 revenue per region to identify which territories
-- are growing and which are stagnating. Uses a CTE with conditional
-- aggregation to pivot years into columns in a single table scan.
--
-- Growth % = (2024 Revenue − 2023 Revenue) / 2023 Revenue × 100
-- ============================================================================

WITH regional_yearly AS (
    SELECT
        c.region,
        CAST(strftime('%Y', o.order_date) AS INTEGER) AS revenue_year,
        COUNT(DISTINCT o.order_id)                    AS order_count,
        SUM(oi.line_total)                            AS gross_revenue
    FROM orders o
    JOIN customers c    ON c.customer_id = o.customer_id
    JOIN order_items oi ON oi.order_id = o.order_id
    WHERE o.order_status IN ('Completed', 'Shipped')
      AND strftime('%Y', o.order_date) IN ('2023', '2024')
    GROUP BY c.region, strftime('%Y', o.order_date)
)
SELECT
    region,
    SUM(CASE WHEN revenue_year = 2023 THEN order_count ELSE 0 END)    AS orders_2023,
    SUM(CASE WHEN revenue_year = 2024 THEN order_count ELSE 0 END)    AS orders_2024,
    ROUND(SUM(CASE WHEN revenue_year = 2023 THEN gross_revenue ELSE 0 END), 2)
                                                                       AS revenue_2023,
    ROUND(SUM(CASE WHEN revenue_year = 2024 THEN gross_revenue ELSE 0 END), 2)
                                                                       AS revenue_2024,
    ROUND(
        SUM(CASE WHEN revenue_year = 2024 THEN gross_revenue ELSE 0 END)
        - SUM(CASE WHEN revenue_year = 2023 THEN gross_revenue ELSE 0 END), 2
    )                                                                  AS revenue_change,
    ROUND(
        (SUM(CASE WHEN revenue_year = 2024 THEN gross_revenue ELSE 0 END)
         - SUM(CASE WHEN revenue_year = 2023 THEN gross_revenue ELSE 0 END))
        / SUM(CASE WHEN revenue_year = 2023 THEN gross_revenue ELSE 0 END) * 100, 2
    )                                                                  AS yoy_growth_pct,
    CASE
        WHEN SUM(CASE WHEN revenue_year = 2024 THEN gross_revenue ELSE 0 END)
           > SUM(CASE WHEN revenue_year = 2023 THEN gross_revenue ELSE 0 END)
        THEN 'Growing'
        ELSE 'Declining'
    END                                                                AS trend
FROM regional_yearly
GROUP BY region
ORDER BY yoy_growth_pct DESC;
