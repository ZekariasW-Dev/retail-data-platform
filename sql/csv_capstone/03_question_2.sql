-- =====================================================
-- QUESTION 2: CUSTOMER-LEVEL SALES ANALYSIS
-- =====================================================
WITH customer_summary AS (
    SELECT
        c.customer_id,
        c.customer_name,
        COUNT(o.order_id) AS completed_orders,
        COALESCE(SUM(o.total_amount), 0) AS total_spending
    FROM sql_capstone.customers c
    LEFT JOIN sql_capstone.orders o
        ON c.customer_id = o.customer_id
        AND o.order_status = 'Completed'
    GROUP BY
        c.customer_id,
        c.customer_name
),
customer_categories AS (
    SELECT
        *,
        CASE
            WHEN total_spending > 1500000 THEN 'High'
            WHEN total_spending >= 500000 THEN 'Medium'
            ELSE 'Low'
        END AS spending_category
    FROM customer_summary
),
qualified_customers AS (
    SELECT *
    FROM customer_categories
    WHERE completed_orders >= 5
      AND total_spending > 1500000
)
-- Part 1: Count qualifying customers and highest spending
SELECT
    COUNT(*) AS qualifying_customers,
    MAX(total_spending) AS highest_customer_spending
FROM qualified_customers;
-- Part 2: Identify the highest-spending customer
WITH customer_summary AS (
    SELECT
        c.customer_id,
        c.customer_name,
        COUNT(o.order_id) AS completed_orders,
        SUM(o.total_amount) AS total_spending
    FROM sql_capstone.customers c
    JOIN sql_capstone.orders o
        ON c.customer_id = o.customer_id
    WHERE o.order_status = 'Completed'
    GROUP BY c.customer_id, c.customer_name
)
SELECT
    customer_id,
    customer_name,
    completed_orders,
    total_spending
FROM customer_summary
WHERE completed_orders >= 5
  AND total_spending > 1500000
ORDER BY total_spending DESC
LIMIT 1;
-- ACTUAL RESULTS:
-- Qualifying customers: 150
-- Highest spending: 32,870,570.67
-- Customer ID: 1011
-- Customer name: Grace Wilson
-- Completed orders: 40
