-- =====================================================
-- DATABASE OBJECTS: INDEX, TRANSACTION, AND FUNCTION
-- =====================================================
-- Part 1: Create the required index
CREATE INDEX IF NOT EXISTS idx_orders_customer_id
ON sql_capstone.orders(customer_id);
-- Part 2: Demonstrate UPDATE and ROLLBACK safely
BEGIN;
UPDATE sql_capstone.customers
SET region = 'Test Region'
WHERE customer_id = 1001;
-- Check the temporary update
SELECT customer_id, region
FROM sql_capstone.customers
WHERE customer_id = 1001;
-- Restore the original data
ROLLBACK;
-- Confirm the original value is restored
SELECT customer_id, region
FROM sql_capstone.customers
WHERE customer_id = 1001;
-- Part 3: Create the customer order summary function
CREATE OR REPLACE FUNCTION sql_capstone.fn_customer_order_summary(
    p_customer_id INTEGER
)
RETURNS TABLE (
    customer_id INTEGER,
    customer_name VARCHAR,
    region VARCHAR,
    total_orders BIGINT,
    completed_orders BIGINT,
    total_completed_spending NUMERIC
)
LANGUAGE SQL
AS $$
    SELECT
        c.customer_id,
        c.customer_name,
        c.region,
        COUNT(o.order_id),
        COUNT(o.order_id) FILTER (
            WHERE o.order_status = 'Completed'
        ),
        COALESCE(
            SUM(o.total_amount) FILTER (
                WHERE o.order_status = 'Completed'
            ),
            0
        )
    FROM sql_capstone.customers c
    LEFT JOIN sql_capstone.orders o
        ON c.customer_id = o.customer_id
    WHERE c.customer_id = p_customer_id
    GROUP BY
        c.customer_id,
        c.customer_name,
        c.region;
$$;
-- Part 4: Test the function
SELECT *
FROM sql_capstone.fn_customer_order_summary(1011);
-- ACTUAL RESULTS:
-- Index: idx_orders_customer_id
-- Transaction: customer 1001 region restored to Accra
-- Function test:
-- Customer ID: 1011
-- Customer name: Grace Wilson
-- Total orders: 44
-- Completed orders: 40
-- Total completed spending: 32,870,570.67
