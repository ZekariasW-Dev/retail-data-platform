-- ============================================================
-- ONLINE RETAIL DATA PLATFORM
-- BUSINESS ANALYSIS QUERIES
-- ============================================================
-- ------------------------------------------------------------
-- QUESTION 1:
-- What is the monthly revenue, and how does it compare
-- with the previous month?
-- Technique: CTE + LAG
-- Revenue definition: completed orders' order_total.
-- ------------------------------------------------------------
WITH monthly_revenue AS (
    SELECT
        DATE_TRUNC('month', order_date)::date AS revenue_month,
        SUM(order_total) AS monthly_revenue
    FROM marts.fct_orders
    WHERE order_status = 'completed'
    GROUP BY DATE_TRUNC('month', order_date)::date
),
revenue_comparison AS (
    SELECT
        revenue_month,
        monthly_revenue,
        LAG(monthly_revenue) OVER (
            ORDER BY revenue_month
        ) AS previous_month_revenue
    FROM monthly_revenue
)
SELECT
    revenue_month,
    ROUND(monthly_revenue, 2) AS monthly_revenue,
    ROUND(previous_month_revenue, 2) AS previous_month_revenue,
    ROUND(
        monthly_revenue - previous_month_revenue,
        2
    ) AS revenue_difference,
    ROUND(
        100.0 * (monthly_revenue - previous_month_revenue)
        / NULLIF(previous_month_revenue, 0),
        2
    ) AS percentage_change
FROM revenue_comparison
ORDER BY revenue_month;
-- ------------------------------------------------------------
-- QUESTION 2:
-- What are the top 5 products by revenue within each category?
-- Technique: ROW_NUMBER window function.
-- Revenue definition: gross line amount before discounts.
-- ------------------------------------------------------------
WITH product_revenue AS (
    SELECT
        p.category_key,
        p.category_name,
        p.product_key,
        p.product_name,
        SUM(oi.gross_line_amount) AS gross_revenue
    FROM marts.fct_order_items AS oi
    INNER JOIN marts.dim_products AS p
        ON oi.product_key = p.product_key
    WHERE oi.order_status = 'completed'
    GROUP BY
        p.category_key,
        p.category_name,
        p.product_key,
        p.product_name
),
ranked_products AS (
    SELECT
        *,
        ROW_NUMBER() OVER (
            PARTITION BY category_key
            ORDER BY gross_revenue DESC
        ) AS product_rank
    FROM product_revenue
)
SELECT
    category_name,
    product_name,
    ROUND(gross_revenue, 2) AS gross_revenue,
    product_rank
FROM ranked_products
WHERE product_rank <= 5
ORDER BY category_name, product_rank;
-- ------------------------------------------------------------
-- QUESTION 3:
-- What is each customer's lifetime value, and which tier
-- (Gold, Silver, Bronze) are they in?
-- Technique: CTE + NTILE.
-- Lifetime value: sum of completed order totals.
-- Tiers are relative thirds of the customer population.
-- ------------------------------------------------------------
WITH customer_lifetime_value AS (
    SELECT
        c.customer_key,
        c.customer_id,
        COALESCE(SUM(o.order_total), 0) AS lifetime_value
    FROM marts.dim_customers AS c
    LEFT JOIN marts.fct_orders AS o
        ON c.customer_key = o.customer_key
        AND o.order_status = 'completed'
    GROUP BY
        c.customer_key,
        c.customer_id
),
customer_tiers AS (
    SELECT
        *,
        NTILE(3) OVER (
            ORDER BY lifetime_value DESC
        ) AS tier_number
    FROM customer_lifetime_value
)
SELECT
    customer_id,
    ROUND(lifetime_value, 2) AS lifetime_value,
    CASE tier_number
        WHEN 1 THEN 'Gold'
        WHEN 2 THEN 'Silver'
        WHEN 3 THEN 'Bronze'
    END AS customer_tier
FROM customer_tiers
ORDER BY lifetime_value DESC;
-- ------------------------------------------------------------
-- QUESTION 4:
-- What is the payment success rate by payment method?
-- Success rate = successful payment records / all payment
-- records for that method.
-- ------------------------------------------------------------
SELECT
    payment_method,
    COUNT(*) AS total_payments,
    COUNT(*) FILTER (
        WHERE payment_status = 'successful'
    ) AS successful_payments,
    ROUND(
        100.0 * COUNT(*) FILTER (
            WHERE payment_status = 'successful'
        ) / NULLIF(COUNT(*), 0),
        2
    ) AS success_rate_percentage
FROM marts.fct_payments
GROUP BY payment_method
ORDER BY success_rate_percentage DESC;
-- ------------------------------------------------------------
-- QUESTION 5:
-- How many customers are new versus returning each month?
-- New = customer's first completed order is in that month.
-- Returning = customer ordered in that month after their
-- first completed order month.
-- ------------------------------------------------------------
WITH customer_first_order AS (
    SELECT
        customer_key,
        DATE_TRUNC('month', MIN(order_date))::date
            AS first_order_month
    FROM marts.fct_orders
    WHERE order_status = 'completed'
    GROUP BY customer_key
),
monthly_customer_activity AS (
    SELECT DISTINCT
        customer_key,
        DATE_TRUNC('month', order_date)::date AS activity_month
    FROM marts.fct_orders
    WHERE order_status = 'completed'
)
SELECT
    a.activity_month,
    COUNT(*) FILTER (
        WHERE a.activity_month = f.first_order_month
    ) AS new_customers,
    COUNT(*) FILTER (
        WHERE a.activity_month > f.first_order_month
    ) AS returning_customers
FROM monthly_customer_activity AS a
INNER JOIN customer_first_order AS f
    ON a.customer_key = f.customer_key
GROUP BY a.activity_month
ORDER BY a.activity_month;
-- ============================================================
-- END OF BUSINESS ANALYSIS QUERIES
-- ============================================================