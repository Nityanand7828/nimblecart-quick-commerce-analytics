-- =====================================================================
-- NimbleCart Quick-Commerce Analytics  |  02_business_queries.sql
-- 16 business questions answered in SQL (SQLite syntax).
-- Concepts used: JOINs, GROUP BY/HAVING, CASE WHEN, CTEs, subqueries,
-- window functions (LAG, ROW_NUMBER, DENSE_RANK, NTILE, running SUM).
-- Revenue KPIs use delivered orders only.
-- =====================================================================

-- Q1. Monthly net revenue, orders, AOV and month-over-month growth
-- Concepts: CTE, aggregation, LAG() window function
WITH monthly AS (
    SELECT strftime('%Y-%m', order_datetime)          AS month,
           ROUND(SUM(net_revenue_inr), 0)             AS net_revenue,
           COUNT(*)                                   AS orders,
           ROUND(AVG(net_revenue_inr), 1)             AS aov
    FROM fact_orders
    WHERE order_status = 'Delivered'
    GROUP BY 1
)
SELECT month, net_revenue, orders, aov,
       ROUND(100.0 * (net_revenue - LAG(net_revenue) OVER (ORDER BY month))
             / LAG(net_revenue) OVER (ORDER BY month), 1) AS mom_growth_pct
FROM monthly
ORDER BY month;

-- Q2. Year-over-year revenue growth by city
-- Concepts: conditional aggregation (CASE inside SUM), JOIN to dimension
SELECT s.city, s.city_tier,
       ROUND(SUM(CASE WHEN strftime('%Y', o.order_datetime) = '2024' THEN o.net_revenue_inr ELSE 0 END), 0) AS revenue_2024,
       ROUND(SUM(CASE WHEN strftime('%Y', o.order_datetime) = '2025' THEN o.net_revenue_inr ELSE 0 END), 0) AS revenue_2025,
       ROUND(100.0 * SUM(CASE WHEN strftime('%Y', o.order_datetime) = '2025' THEN o.net_revenue_inr ELSE 0 END)
             / NULLIF(SUM(CASE WHEN strftime('%Y', o.order_datetime) = '2024' THEN o.net_revenue_inr ELSE 0 END), 0) - 100, 1) AS yoy_growth_pct
FROM fact_orders o
JOIN dim_stores s ON s.store_id = o.store_id
WHERE o.order_status = 'Delivered'
GROUP BY s.city, s.city_tier
ORDER BY revenue_2025 DESC;

-- Q3. Top 3 products by revenue inside every category
-- Concepts: CTE + ROW_NUMBER() OVER (PARTITION BY ...)
WITH product_sales AS (
    SELECT p.category, p.product_name,
           ROUND(SUM(i.line_total_inr), 0) AS revenue,
           SUM(i.quantity)                 AS units
    FROM fact_order_items i
    JOIN fact_orders  o ON o.order_id = i.order_id AND o.order_status = 'Delivered'
    JOIN dim_products p ON p.product_id = i.product_id
    GROUP BY p.category, p.product_name
), ranked AS (
    SELECT *, ROW_NUMBER() OVER (PARTITION BY category ORDER BY revenue DESC) AS rn
    FROM product_sales
)
SELECT category, rn AS rank_in_category, product_name, revenue, units
FROM ranked
WHERE rn <= 3
ORDER BY category, rn;

-- Q4. Category margin and refund health
-- Concepts: two CTEs joined together, ratio KPIs
WITH sales AS (
    SELECT p.category, SUM(i.line_total_inr) AS revenue, SUM(i.line_cost_inr) AS cost
    FROM fact_order_items i
    JOIN fact_orders o  ON o.order_id = i.order_id AND o.order_status = 'Delivered'
    JOIN dim_products p ON p.product_id = i.product_id
    GROUP BY p.category
), refunds AS (
    SELECT p.category, SUM(r.refund_amount_inr) AS refunded
    FROM fact_refunds r JOIN dim_products p ON p.product_id = r.product_id
    GROUP BY p.category
)
SELECT s.category,
       ROUND(s.revenue, 0)                                  AS revenue,
       ROUND(100.0 * (s.revenue - s.cost) / s.revenue, 1)   AS gross_margin_pct,
       ROUND(100.0 * COALESCE(r.refunded, 0) / s.revenue, 2) AS refund_rate_pct
FROM sales s LEFT JOIN refunds r ON r.category = s.category
ORDER BY revenue DESC;

-- Q5. Dark-store scorecard for 2025 (operations MIS report)
-- Concepts: LEFT JOIN of fact tables, CASE, AVG of a 0/1 flag = percentage
SELECT s.store_name, s.city,
       COUNT(*)                                                               AS total_orders,
       ROUND(100.0 * SUM(CASE WHEN o.order_status = 'Cancelled' THEN 1 ELSE 0 END) / COUNT(*), 2) AS cancel_rate_pct,
       ROUND(100.0 * AVG(d.is_on_time), 1)                                    AS on_time_pct,
       ROUND(AVG(d.actual_delivery_minutes), 1)                               AS avg_delivery_min,
       ROUND(AVG(d.customer_rating), 2)                                       AS avg_rating,
       ROUND(SUM(o.net_revenue_inr), 0)                                       AS net_revenue
FROM fact_orders o
JOIN dim_stores s           ON s.store_id = o.store_id
LEFT JOIN fact_deliveries d ON d.order_id = o.order_id
WHERE o.order_datetime >= '2025-01-01'
GROUP BY s.store_name, s.city
ORDER BY on_time_pct ASC;

-- Q6. Stores below the network on-time average in 2025, ranked
-- Concepts: scalar subquery, HAVING, DENSE_RANK()
SELECT s.store_name, s.city,
       ROUND(100.0 * AVG(d.is_on_time), 1) AS on_time_pct,
       DENSE_RANK() OVER (ORDER BY AVG(d.is_on_time)) AS worst_rank
FROM fact_deliveries d
JOIN fact_orders o ON o.order_id = d.order_id
JOIN dim_stores s  ON s.store_id = o.store_id
WHERE o.order_datetime >= '2025-01-01'
GROUP BY s.store_name, s.city
HAVING AVG(d.is_on_time) < (SELECT AVG(d2.is_on_time)
                            FROM fact_deliveries d2 JOIN fact_orders o2 ON o2.order_id = d2.order_id
                            WHERE o2.order_datetime >= '2025-01-01')
ORDER BY worst_rank;

-- Q7. Does a late FIRST order hurt repeat purchase?
-- Concepts: CTEs, join on first order, conditional averages
WITH first_orders AS (
    SELECT o.customer_id, d.is_on_time
    FROM fact_orders o
    JOIN fact_deliveries d ON d.order_id = o.order_id
    WHERE o.customer_order_seq = 1 AND d.is_on_time IS NOT NULL
), lifetime AS (
    SELECT customer_id, COUNT(*) AS delivered_orders
    FROM fact_orders WHERE order_status = 'Delivered'
    GROUP BY customer_id
)
SELECT CASE WHEN f.is_on_time = 1 THEN 'First order on time' ELSE 'First order late' END AS first_experience,
       COUNT(*)                                                                         AS customers,
       ROUND(100.0 * AVG(CASE WHEN l.delivered_orders >= 2 THEN 1 ELSE 0 END), 1)       AS repeat_rate_pct,
       ROUND(AVG(l.delivered_orders), 1)                                                AS avg_lifetime_orders
FROM first_orders f JOIN lifetime l ON l.customer_id = f.customer_id
GROUP BY 1;

-- Q8. Customer rating by delivery delay bucket
-- Concepts: CASE bucketing, GROUP BY on derived column
SELECT CASE WHEN delay_minutes = 0 THEN '0. On time'
            WHEN delay_minutes <= 3 THEN '1. Late 1-3 min'
            WHEN delay_minutes <= 6 THEN '2. Late 4-6 min'
            ELSE '3. Late 7+ min' END              AS delay_bucket,
       COUNT(*)                                    AS deliveries,
       ROUND(AVG(customer_rating), 2)              AS avg_rating,
       COUNT(customer_rating)                      AS rated_orders
FROM fact_deliveries
WHERE actual_delivery_minutes IS NOT NULL
GROUP BY 1
ORDER BY 1;

-- Q9. Coupon profitability: which coupons lose money per order?
-- Concepts: aggregation, ratio of sums vs average
SELECT coupon_code,
       COUNT(*)                                 AS orders,
       ROUND(AVG(net_revenue_inr), 0)           AS aov,
       ROUND(SUM(coupon_discount_inr), 0)       AS total_discount,
       ROUND(AVG(contribution_margin_inr), 1)   AS contribution_per_order
FROM fact_orders
WHERE order_status = 'Delivered'
GROUP BY coupon_code
ORDER BY contribution_per_order;

-- Q10. Customer acquisition cost (CAC) vs value created, by channel
-- Concepts: three CTEs, LEFT JOIN, NULLIF to avoid divide-by-zero
WITH spend AS (
    SELECT channel, SUM(spend_inr) AS spend FROM fact_marketing_spend GROUP BY channel
), new_cust AS (
    SELECT acquisition_channel AS channel, COUNT(*) AS customers FROM dim_customers GROUP BY 1
), value AS (
    SELECT c.acquisition_channel AS channel, SUM(o.contribution_margin_inr) AS contribution
    FROM dim_customers c
    JOIN fact_orders o ON o.customer_id = c.customer_id AND o.order_status = 'Delivered'
    GROUP BY 1
)
SELECT n.channel, n.customers,
       ROUND(COALESCE(s.spend, 0), 0)                          AS spend,
       ROUND(COALESCE(s.spend, 0) / n.customers, 0)            AS cac,
       ROUND(v.contribution / n.customers, 0)                  AS contribution_per_customer,
       ROUND((v.contribution / n.customers) / NULLIF(COALESCE(s.spend, 0) / n.customers, 0), 2) AS value_to_cac_ratio
FROM new_cust n
LEFT JOIN spend s ON s.channel = n.channel
LEFT JOIN value v ON v.channel = n.channel
ORDER BY value_to_cac_ratio;

-- Q11. RFM segmentation with NTILE()
-- Concepts: NTILE(5) scoring, nested CTEs, CASE segmentation
WITH base AS (
    SELECT customer_id,
           julianday('2026-01-01') - julianday(MAX(order_datetime)) AS recency_days,
           COUNT(*)                                               AS frequency,
           SUM(net_revenue_inr)                                   AS monetary
    FROM fact_orders WHERE order_status = 'Delivered'
    GROUP BY customer_id
), scored AS (
    SELECT *,
           NTILE(5) OVER (ORDER BY recency_days DESC) AS r,
           NTILE(5) OVER (ORDER BY frequency)         AS f,
           NTILE(5) OVER (ORDER BY monetary)          AS m
    FROM base
), seg AS (
    SELECT *, CASE WHEN r >= 4 AND f >= 4 THEN 'Champions'
                   WHEN r >= 3 AND f >= 3 THEN 'Loyal Customers'
                   WHEN r >= 4 AND f <= 2 THEN 'New / Promising'
                   WHEN r <= 2 AND f >= 3 THEN 'At Risk'
                   WHEN r = 3  AND f <= 2 THEN 'Need Attention'
                   ELSE 'Hibernating / Lost' END AS segment
    FROM scored
)
SELECT segment, COUNT(*) AS customers,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1)             AS customer_share_pct,
       ROUND(100.0 * SUM(monetary) / SUM(SUM(monetary)) OVER (), 1)   AS revenue_share_pct,
       ROUND(AVG(frequency), 1)                                       AS avg_orders
FROM seg GROUP BY segment ORDER BY revenue_share_pct DESC;

-- Q12. Pareto check: how many customers make 80% of revenue?
-- Concepts: running total with SUM() OVER (ORDER BY ...)
WITH cust_rev AS (
    SELECT customer_id, SUM(net_revenue_inr) AS revenue
    FROM fact_orders WHERE order_status = 'Delivered' GROUP BY customer_id
), running AS (
    SELECT customer_id, revenue,
           SUM(revenue) OVER (ORDER BY revenue DESC ROWS UNBOUNDED PRECEDING) / SUM(revenue) OVER () AS cum_share,
           ROW_NUMBER() OVER (ORDER BY revenue DESC) AS rn,
           COUNT(*) OVER () AS total_customers
    FROM cust_rev
)
SELECT MIN(rn)                                        AS customers_for_80pct_revenue,
       MAX(total_customers)                           AS total_customers,
       ROUND(100.0 * MIN(rn) / MAX(total_customers), 1) AS pct_of_customers
FROM running WHERE cum_share >= 0.80;

-- Q13. Peak ordering hours (share of orders by hour)
-- Concepts: window function over an aggregate for % of total
SELECT order_hour,
       COUNT(*)                                            AS orders,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2)  AS share_pct,
       ROUND(AVG(net_revenue_inr), 0)                      AS aov
FROM fact_orders WHERE order_status = 'Delivered'
GROUP BY order_hour
ORDER BY orders DESC
LIMIT 6;

-- Q14. NimblePass members vs non-members
-- Concepts: LEFT JOIN to keep customers with zero orders, COALESCE
SELECT c.is_nimblepass_member,
       COUNT(DISTINCT c.customer_id)                                   AS customers,
       ROUND(1.0 * COUNT(o.order_id) / COUNT(DISTINCT c.customer_id), 1) AS orders_per_customer,
       ROUND(COALESCE(SUM(o.net_revenue_inr), 0) / COUNT(DISTINCT c.customer_id), 0) AS revenue_per_customer,
       ROUND(AVG(o.net_revenue_inr), 0)                                AS aov
FROM dim_customers c
LEFT JOIN fact_orders o ON o.customer_id = c.customer_id AND o.order_status = 'Delivered'
GROUP BY c.is_nimblepass_member;

-- Q15. Fruits & Vegetables refund rate: monsoon vs rest of year
-- Concepts: CASE on month, joins across 4 tables
WITH fv_sales AS (
    SELECT CASE WHEN CAST(strftime('%m', o.order_datetime) AS INTEGER) BETWEEN 6 AND 9 THEN 'Monsoon (Jun-Sep)' ELSE 'Rest of year' END AS season,
           SUM(i.line_total_inr) AS revenue
    FROM fact_order_items i
    JOIN fact_orders o  ON o.order_id = i.order_id AND o.order_status = 'Delivered'
    JOIN dim_products p ON p.product_id = i.product_id AND p.category = 'Fruits & Vegetables'
    GROUP BY 1
), fv_ref AS (
    SELECT CASE WHEN CAST(strftime('%m', o.order_datetime) AS INTEGER) BETWEEN 6 AND 9 THEN 'Monsoon (Jun-Sep)' ELSE 'Rest of year' END AS season,
           SUM(r.refund_amount_inr) AS refunded
    FROM fact_refunds r
    JOIN fact_orders o  ON o.order_id = r.order_id
    JOIN dim_products p ON p.product_id = r.product_id AND p.category = 'Fruits & Vegetables'
    GROUP BY 1
)
SELECT s.season, ROUND(s.revenue, 0) AS fv_revenue, ROUND(r.refunded, 0) AS fv_refunds,
       ROUND(100.0 * r.refunded / s.revenue, 2) AS refund_rate_pct
FROM fv_sales s JOIN fv_ref r ON r.season = s.season;

-- Q16. Data-quality checks after cleaning (should all be 0)
-- Concepts: anti-joins (LEFT JOIN ... IS NULL), UNION ALL
SELECT 'orders without a customer'  AS check_name, COUNT(*) AS bad_rows
FROM fact_orders o LEFT JOIN dim_customers c ON c.customer_id = o.customer_id WHERE c.customer_id IS NULL
UNION ALL
SELECT 'items without an order', COUNT(*)
FROM fact_order_items i LEFT JOIN fact_orders o ON o.order_id = i.order_id WHERE o.order_id IS NULL
UNION ALL
SELECT 'items with quantity <= 0', COUNT(*) FROM fact_order_items WHERE quantity <= 0
UNION ALL
SELECT 'ratings outside 1-5', COUNT(*) FROM fact_deliveries WHERE customer_rating NOT BETWEEN 1 AND 5
UNION ALL
SELECT 'duplicate order ids', COUNT(*) - COUNT(DISTINCT order_id) FROM fact_orders;
