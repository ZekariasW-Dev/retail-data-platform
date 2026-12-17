-- =====================================================
-- QUESTION 5: COMPLETED SALES VIEW AND TOP PRODUCT
-- =====================================================
-- Part 1: Create a view for completed sales
CREATE OR REPLACE VIEW sql_capstone.vw_completed_sales AS
SELECT
    o.order_id,
    o.order_date,
    c.customer_name,
    c.region,
    c.segment,
    p.product_name,
    p.category,
    o.quantity,
    o.total_amount,
    o.sales_channel
FROM sql_capstone.orders o
JOIN sql_capstone.customers c
    ON o.customer_id = c.customer_id
JOIN sql_capstone.products p
    ON o.product_id = p.product_id
WHERE o.order_status = 'Completed';
-- Part 2: Check the number of completed sales records
SELECT COUNT(*) AS completed_sales_records
FROM sql_capstone.vw_completed_sales;
-- Part 3: Find the product with the highest total completed sales
SELECT
    product_name,
    category,
    SUM(quantity) AS total_quantity_sold,
    ROUND(SUM(total_amount), 2) AS total_completed_sales
FROM sql_capstone.vw_completed_sales
GROUP BY product_name, category
ORDER BY total_completed_sales DESC
LIMIT 1;
-- ACTUAL RESULTS:
-- Completed sales records: 5,284
-- Highest-revenue product: Laptop
-- Category: Technology
-- Quantity sold: 907
-- Total completed sales: 735,268,212.72
