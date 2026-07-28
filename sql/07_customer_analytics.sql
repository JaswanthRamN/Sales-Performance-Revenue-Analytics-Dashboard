-- ============================================================================
-- CUSTOMER ANALYTICS: Churn, Retention, Repeat Purchases & Segmentation
-- Sales Performance & Revenue Analytics Dashboard
-- ============================================================================
-- Author     : JaswanthRamN
-- Created    : 2026-07-28
-- Description: Customer lifecycle KPIs measuring health, loyalty, and value.
--
-- KPI DEFINITIONS:
-- ─────────────────────────────────────────────────────────────────────────────
-- Churn Rate       : % of customers who stopped purchasing within a defined
--                    period (90 days of inactivity = churned).
-- Retention Rate   : % of customers from a cohort who return to purchase in
--                    the following period. Retention = 1 − Churn.
-- Repeat Purchase  : % of customers who made more than one order.
--   Rate             High repeat rate = strong loyalty and product-market fit.
-- Conversion Rate  : % of registered customers who placed at least one order.
--                    Measures how well the funnel converts registrations to buyers.
-- Customer         : Behavioral grouping (RFM-based) that classifies customers
--   Segmentation     by Recency, Frequency, and Monetary value for targeting.
-- ─────────────────────────────────────────────────────────────────────────────
--
-- Reference Date: '2025-06-30' (last order date in dataset)
-- Churn Window:   90 days of no purchases = churned
-- ============================================================================


-- ============================================================================
-- 1. CUSTOMER CHURN ANALYSIS
-- ============================================================================
-- Business Meaning: Churn identifies customers who have stopped buying.
-- A churned customer is one whose last purchase was more than 90 days ago
-- relative to the dataset end date (2025-06-30). High churn erodes revenue
-- and increases customer acquisition cost (CAC) pressure.
--
-- Churn Rate = Churned Customers / Total Active Customers × 100
-- ============================================================================

-- 1a. Overall churn rate
WITH customer_activity AS (
    SELECT
        c.customer_id,
        c.customer_segment,
        c.region,
        c.is_active,
        MAX(o.order_date)                                       AS last_order_date,
        COUNT(DISTINCT o.order_id)                              AS lifetime_orders,
        JULIANDAY('2025-06-30') - JULIANDAY(MAX(o.order_date)) AS days_since_last_order
    FROM customers c
    LEFT JOIN orders o ON o.customer_id = c.customer_id
                       AND o.order_status NOT IN ('Cancelled')
    GROUP BY c.customer_id, c.customer_segment, c.region, c.is_active
)
SELECT
    COUNT(*)                                                    AS total_customers,
    SUM(CASE WHEN days_since_last_order > 90 OR last_order_date IS NULL THEN 1 ELSE 0 END)
                                                                AS churned_customers,
    SUM(CASE WHEN days_since_last_order <= 90 THEN 1 ELSE 0 END)
                                                                AS active_customers,
    ROUND(
        SUM(CASE WHEN days_since_last_order > 90 OR last_order_date IS NULL THEN 1 ELSE 0 END)
        * 100.0 / COUNT(*), 2
    )                                                           AS churn_rate_pct,
    ROUND(
        SUM(CASE WHEN days_since_last_order <= 90 THEN 1 ELSE 0 END)
        * 100.0 / COUNT(*), 2
    )                                                           AS active_rate_pct
FROM customer_activity;


-- 1b. Churn rate by segment
WITH customer_activity AS (
    SELECT
        c.customer_id,
        c.customer_segment,
        MAX(o.order_date)                                       AS last_order_date,
        JULIANDAY('2025-06-30') - JULIANDAY(MAX(o.order_date)) AS days_since_last_order
    FROM customers c
    LEFT JOIN orders o ON o.customer_id = c.customer_id
                       AND o.order_status NOT IN ('Cancelled')
    GROUP BY c.customer_id, c.customer_segment
)
SELECT
    customer_segment,
    COUNT(*)                                                    AS total_customers,
    SUM(CASE WHEN days_since_last_order > 90 OR last_order_date IS NULL THEN 1 ELSE 0 END)
                                                                AS churned,
    ROUND(
        SUM(CASE WHEN days_since_last_order > 90 OR last_order_date IS NULL THEN 1 ELSE 0 END)
        * 100.0 / COUNT(*), 2
    )                                                           AS churn_rate_pct
FROM customer_activity
GROUP BY customer_segment
ORDER BY churn_rate_pct DESC;


-- 1c. Churn rate by region
WITH customer_activity AS (
    SELECT
        c.customer_id,
        c.region,
        MAX(o.order_date)                                       AS last_order_date,
        JULIANDAY('2025-06-30') - JULIANDAY(MAX(o.order_date)) AS days_since_last_order
    FROM customers c
    LEFT JOIN orders o ON o.customer_id = c.customer_id
                       AND o.order_status NOT IN ('Cancelled')
    GROUP BY c.customer_id, c.region
)
SELECT
    region,
    COUNT(*)                                                    AS total_customers,
    SUM(CASE WHEN days_since_last_order > 90 OR last_order_date IS NULL THEN 1 ELSE 0 END)
                                                                AS churned,
    ROUND(
        SUM(CASE WHEN days_since_last_order > 90 OR last_order_date IS NULL THEN 1 ELSE 0 END)
        * 100.0 / COUNT(*), 2
    )                                                           AS churn_rate_pct
FROM customer_activity
GROUP BY region
ORDER BY churn_rate_pct DESC;


-- ============================================================================
-- 2. RETENTION RATE (Monthly Cohort Retention)
-- ============================================================================
-- Business Meaning: Retention measures how many customers return after their
-- first purchase. High retention means the product/service delivers ongoing
-- value. Cohort analysis groups customers by their first-purchase month to
-- track how each cohort's activity decays over time.
--
-- Retention Rate = Customers Active in Period N / Cohort Size × 100
-- ============================================================================

WITH customer_cohort AS (
    SELECT
        o.customer_id,
        MIN(strftime('%Y-%m', o.order_date))  AS cohort_month
    FROM orders o
    WHERE o.order_status NOT IN ('Cancelled')
      AND o.customer_id IS NOT NULL
    GROUP BY o.customer_id
),
customer_orders AS (
    SELECT
        o.customer_id,
        strftime('%Y-%m', o.order_date)       AS order_month
    FROM orders o
    WHERE o.order_status NOT IN ('Cancelled')
      AND o.customer_id IS NOT NULL
    GROUP BY o.customer_id, strftime('%Y-%m', o.order_date)
)
SELECT
    cc.cohort_month,
    COUNT(DISTINCT cc.customer_id)                              AS cohort_size,
    COUNT(DISTINCT CASE
        WHEN co.order_month > cc.cohort_month THEN co.customer_id
    END)                                                        AS returned_customers,
    ROUND(
        COUNT(DISTINCT CASE
            WHEN co.order_month > cc.cohort_month THEN co.customer_id
        END) * 100.0 / COUNT(DISTINCT cc.customer_id), 2
    )                                                           AS retention_rate_pct
FROM customer_cohort cc
LEFT JOIN customer_orders co ON co.customer_id = cc.customer_id
GROUP BY cc.cohort_month
ORDER BY cc.cohort_month;


-- ============================================================================
-- 3. REPEAT PURCHASE RATE
-- ============================================================================
-- Business Meaning: Measures customer loyalty — what percentage of buyers
-- come back for a second (or more) purchase. A high repeat rate indicates
-- strong product satisfaction and customer lifetime value (CLV).
--
-- Repeat Rate = Customers with 2+ Orders / Total Customers with Orders × 100
-- ============================================================================

-- 3a. Overall repeat purchase rate
WITH customer_orders AS (
    SELECT
        o.customer_id,
        COUNT(DISTINCT o.order_id) AS order_count
    FROM orders o
    WHERE o.order_status NOT IN ('Cancelled')
      AND o.customer_id IS NOT NULL
    GROUP BY o.customer_id
)
SELECT
    COUNT(*)                                                    AS total_buyers,
    SUM(CASE WHEN order_count = 1 THEN 1 ELSE 0 END)          AS one_time_buyers,
    SUM(CASE WHEN order_count >= 2 THEN 1 ELSE 0 END)         AS repeat_buyers,
    SUM(CASE WHEN order_count >= 5 THEN 1 ELSE 0 END)         AS loyal_buyers_5plus,
    ROUND(
        SUM(CASE WHEN order_count >= 2 THEN 1 ELSE 0 END) * 100.0
        / COUNT(*), 2
    )                                                           AS repeat_rate_pct,
    ROUND(AVG(order_count * 1.0), 2)                           AS avg_orders_per_buyer
FROM customer_orders;


-- 3b. Repeat rate by customer segment
WITH customer_orders AS (
    SELECT
        o.customer_id,
        c.customer_segment,
        COUNT(DISTINCT o.order_id) AS order_count
    FROM orders o
    JOIN customers c ON c.customer_id = o.customer_id
    WHERE o.order_status NOT IN ('Cancelled')
    GROUP BY o.customer_id, c.customer_segment
)
SELECT
    customer_segment,
    COUNT(*)                                                    AS total_buyers,
    SUM(CASE WHEN order_count >= 2 THEN 1 ELSE 0 END)         AS repeat_buyers,
    ROUND(
        SUM(CASE WHEN order_count >= 2 THEN 1 ELSE 0 END) * 100.0
        / COUNT(*), 2
    )                                                           AS repeat_rate_pct,
    ROUND(AVG(order_count * 1.0), 2)                           AS avg_orders
FROM customer_orders
GROUP BY customer_segment
ORDER BY repeat_rate_pct DESC;


-- ============================================================================
-- 4. CONVERSION RATE
-- ============================================================================
-- Business Meaning: Measures funnel effectiveness — what % of registered
-- customers actually completed a purchase. Low conversion indicates
-- friction in the buying journey or poor acquisition quality.
--
-- Conversion Rate = Customers with ≥1 Completed Order / Total Registered × 100
-- ============================================================================

-- 4a. Overall conversion rate
SELECT
    (SELECT COUNT(*) FROM customers)                            AS total_registered,
    COUNT(DISTINCT o.customer_id)                               AS converted_customers,
    ROUND(
        COUNT(DISTINCT o.customer_id) * 100.0
        / (SELECT COUNT(*) FROM customers), 2
    )                                                           AS conversion_rate_pct
FROM orders o
WHERE o.order_status IN ('Completed', 'Shipped');


-- 4b. Conversion rate by segment
SELECT
    c.customer_segment,
    COUNT(DISTINCT c.customer_id)                               AS registered,
    COUNT(DISTINCT CASE
        WHEN o.order_status IN ('Completed', 'Shipped') THEN o.customer_id
    END)                                                        AS converted,
    ROUND(
        COUNT(DISTINCT CASE
            WHEN o.order_status IN ('Completed', 'Shipped') THEN o.customer_id
        END) * 100.0 / COUNT(DISTINCT c.customer_id), 2
    )                                                           AS conversion_rate_pct
FROM customers c
LEFT JOIN orders o ON o.customer_id = c.customer_id
GROUP BY c.customer_segment
ORDER BY conversion_rate_pct DESC;


-- 4c. Conversion rate by registration cohort (quarterly)
SELECT
    CAST(strftime('%Y', c.registration_date) AS TEXT) || '-Q' ||
    CASE
        WHEN CAST(strftime('%m', c.registration_date) AS INTEGER) BETWEEN 1 AND 3 THEN '1'
        WHEN CAST(strftime('%m', c.registration_date) AS INTEGER) BETWEEN 4 AND 6 THEN '2'
        WHEN CAST(strftime('%m', c.registration_date) AS INTEGER) BETWEEN 7 AND 9 THEN '3'
        ELSE '4'
    END                                                         AS reg_quarter,
    COUNT(DISTINCT c.customer_id)                               AS registered,
    COUNT(DISTINCT o.customer_id)                               AS converted,
    ROUND(
        COUNT(DISTINCT o.customer_id) * 100.0
        / COUNT(DISTINCT c.customer_id), 2
    )                                                           AS conversion_rate_pct
FROM customers c
LEFT JOIN orders o ON o.customer_id = c.customer_id
                   AND o.order_status IN ('Completed', 'Shipped')
GROUP BY reg_quarter
ORDER BY reg_quarter;


-- ============================================================================
-- 5. CUSTOMER SEGMENTATION (RFM-Based)
-- ============================================================================
-- Business Meaning: RFM (Recency, Frequency, Monetary) segmentation
-- classifies customers into actionable groups based on purchase behavior.
-- This enables targeted marketing: re-engage lapsed customers, reward
-- champions, and nurture promising new buyers.
--
-- Scoring (1-5 scale, 5 = best):
--   Recency   : Days since last purchase (lower = better = higher score)
--   Frequency : Total number of orders (higher = better)
--   Monetary  : Total spend (higher = better)
--
-- Segment Labels:
--   Champions      : High R, F, M — best customers
--   Loyal          : High F — frequent buyers
--   At Risk        : Low R, High F — were loyal but haven't bought recently
--   Lost           : Low R, Low F — inactive and infrequent
--   New            : High R, Low F — recently acquired, not yet loyal
-- ============================================================================

WITH rfm_raw AS (
    SELECT
        c.customer_id,
        c.customer_segment                                      AS original_segment,
        c.region,
        JULIANDAY('2025-06-30') - JULIANDAY(MAX(o.order_date)) AS recency_days,
        COUNT(DISTINCT o.order_id)                              AS frequency,
        ROUND(SUM(oi.line_total), 2)                            AS monetary
    FROM customers c
    JOIN orders o       ON o.customer_id = c.customer_id
    JOIN order_items oi ON oi.order_id = o.order_id
    WHERE o.order_status IN ('Completed', 'Shipped')
    GROUP BY c.customer_id, c.customer_segment, c.region
),
rfm_scores AS (
    SELECT
        *,
        NTILE(5) OVER (ORDER BY recency_days ASC)              AS r_score,
        NTILE(5) OVER (ORDER BY frequency DESC)                AS f_score,
        NTILE(5) OVER (ORDER BY monetary DESC)                 AS m_score
    FROM rfm_raw
)
SELECT
    customer_id,
    original_segment,
    region,
    recency_days,
    frequency,
    monetary,
    r_score,
    f_score,
    m_score,
    r_score + f_score + m_score                                 AS rfm_total,
    CASE
        WHEN r_score >= 4 AND f_score >= 4 AND m_score >= 4 THEN 'Champions'
        WHEN f_score >= 4                                       THEN 'Loyal'
        WHEN r_score >= 4 AND f_score <= 2                      THEN 'New Customers'
        WHEN r_score <= 2 AND f_score >= 3                      THEN 'At Risk'
        WHEN r_score <= 2 AND f_score <= 2                      THEN 'Lost'
        WHEN r_score >= 3 AND f_score >= 2                      THEN 'Potential Loyal'
        ELSE 'Needs Attention'
    END                                                         AS rfm_segment
FROM rfm_scores
ORDER BY rfm_total DESC;


-- 5b. RFM segment summary
WITH rfm_raw AS (
    SELECT
        c.customer_id,
        JULIANDAY('2025-06-30') - JULIANDAY(MAX(o.order_date)) AS recency_days,
        COUNT(DISTINCT o.order_id)                              AS frequency,
        SUM(oi.line_total)                                      AS monetary
    FROM customers c
    JOIN orders o       ON o.customer_id = c.customer_id
    JOIN order_items oi ON oi.order_id = o.order_id
    WHERE o.order_status IN ('Completed', 'Shipped')
    GROUP BY c.customer_id
),
rfm_scores AS (
    SELECT
        *,
        NTILE(5) OVER (ORDER BY recency_days ASC)  AS r_score,
        NTILE(5) OVER (ORDER BY frequency DESC)    AS f_score,
        NTILE(5) OVER (ORDER BY monetary DESC)     AS m_score
    FROM rfm_raw
),
rfm_segments AS (
    SELECT
        *,
        CASE
            WHEN r_score >= 4 AND f_score >= 4 AND m_score >= 4 THEN 'Champions'
            WHEN f_score >= 4                                       THEN 'Loyal'
            WHEN r_score >= 4 AND f_score <= 2                      THEN 'New Customers'
            WHEN r_score <= 2 AND f_score >= 3                      THEN 'At Risk'
            WHEN r_score <= 2 AND f_score <= 2                      THEN 'Lost'
            WHEN r_score >= 3 AND f_score >= 2                      THEN 'Potential Loyal'
            ELSE 'Needs Attention'
        END AS rfm_segment
    FROM rfm_scores
)
SELECT
    rfm_segment,
    COUNT(*)                                                    AS customer_count,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2)        AS pct_of_total,
    ROUND(AVG(recency_days), 0)                                AS avg_recency_days,
    ROUND(AVG(frequency), 1)                                   AS avg_frequency,
    ROUND(AVG(monetary), 2)                                    AS avg_monetary,
    ROUND(SUM(monetary), 2)                                    AS total_revenue
FROM rfm_segments
GROUP BY rfm_segment
ORDER BY total_revenue DESC;
