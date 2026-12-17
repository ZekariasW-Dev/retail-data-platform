-- =====================================================
-- QUESTION 3: AVERAGE ORDER VALUE BY PRODUCT CATEGORY
-- =====================================================
SELECT
    p.category,
    COUNT(o.order_id) AS completed_orders,
    ROUND(AVG(o.total_amount), 2) AS average_order_value
FROM sql_capstone.orders o
JOIN sql_capstone.products p
    ON o.product_id = p.product_id
WHERE o.order_status = 'Completed'
GROUP BY p.category
ORDER BY average_order_value DESC;
-- ACTUAL RESULTS:
-- Technology: 2,186 orders | Average: 717,582.74
-- Furniture: 1,312 orders | Average: 525,573.69
-- Accessories: 1,287 orders | Average: 103,454.11
-- Office Supplies: 499 orders | Average: 25,968.80
--
-- Highest average category: Technology
-- Highest average order value: 717,582.74
