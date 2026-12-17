-- =====================================================
-- QUESTION 1: COMPLETED ONLINE SALES
-- =====================================================
-- Requirements:
-- Completed orders
-- Regions: Lagos and Abuja
-- Channels: Web and Mobile
-- Date range: January 1 - June 30, 2026
-- =====================================================
SELECT
    SUM(o.total_amount) AS total_sales,
    COUNT(o.order_id) AS total_orders
FROM sql_capstone.orders o
JOIN sql_capstone.customers c
    ON o.customer_id = c.customer_id
WHERE
    o.order_status = 'Completed'
    AND c.region IN ('Lagos', 'Abuja')
    AND o.sales_channel IN ('Web', 'Mobile')
    AND o.order_date BETWEEN '2026-01-01' AND '2026-06-30';
-- ACTUAL RESULTS:
-- Total sales: 118,392,967.67
-- Total orders: 303
