-- ============================================================
-- ONLINE RETAIL DATA PLATFORM
-- BUSINESS ANALYSIS QUERIES
-- Tables are in the marts schema.
-- ============================================================
-- ============================================================
-- QUERY 1: MONTHLY REVENUE AND PREVIOUS MONTH COMPARISON
-- Business question: How does monthly revenue change over time?
-- Interpretation: Compare each month's completed-order revenue
-- with the previous available month's revenue.
-- ============================================================
WITH monthly_revenue AS (
    SELECT
        DATE_TRUNC('month', order_date)::date AS revenue_month,
        SUM(order_total) AS total_revenue
    FROM marts.fct_orders
    WHERE LOWER(TRIM(order_status)) IN ('completed', 'complete')
    GROUP BY DATE_TRUNC('month', order_date)
),
revenue_comparison AS (
    SELECT
        revenue_month,
        total_revenue,
        LAG(total_revenue) OVER (
            ORDER BY revenue_month
        ) AS previous_month_revenue
    FROM monthly_revenue
)
SELECT
    revenue_month,
    total_revenue,
    previous_month_revenue,
    total_revenue - previous_month_revenue AS revenue_difference
FROM revenue_comparison
ORDER BY revenue_month;
-- ============================================================
-- QUERY 2: TOP 5 PRODUCTS IN EACH CATEGORY
-- Business question: Which products generate the highest
-- gross sales amount in each product category?
-- Interpretation: Rank products within each category by
-- gross sales before discounts.
-- ============================================================
WITH product_sales AS (
    SELECT
        p.category_name,
        p.product_name,
        SUM(oi.gross_line_amount) AS gross_sales
    FROM marts.fct_order_items AS oi
    INNER JOIN marts.dim_products AS p
        ON oi.product_key = p.product_key
    WHERE LOWER(TRIM(oi.order_status)) IN ('completed', 'complete')
    GROUP BY
        p.category_name,
        p.product_name
),
ranked_products AS (
    SELECT
        category_name,
        product_name,
        gross_sales,
        ROW_NUMBER() OVER (
            PARTITION BY category_name
            ORDER BY gross_sales DESC
        ) AS product_rank
    FROM product_sales
)
SELECT
    category_name,
    product_name,
    gross_sales,
    product_rank
FROM ranked_products
WHERE product_rank <= 5
ORDER BY category_name, product_rank;
-- ============================================================
-- QUERY 3: CUSTOMER LIFETIME VALUE AND CUSTOMER TIERS
-- Business question: Which customers contribute the most
-- completed-order revenue?
-- Interpretation: Group customers into Gold, Silver and
-- Bronze tiers based on their completed-order lifetime value.
-- ============================================================
WITH customer_revenue AS (
    SELECT
        customer_key,
        SUM(order_total) AS lifetime_value
    FROM marts.fct_orders
    WHERE LOWER(TRIM(order_status)) IN ('completed', 'complete')
    GROUP BY customer_key
),
customer_values AS (
    SELECT
        c.customer_key,
        c.customer_id,
        CONCAT_WS(' ', c.first_name, c.last_name) AS customer_name,
        COALESCE(cr.lifetime_value, 0) AS lifetime_value
    FROM marts.dim_customers AS c
    LEFT JOIN customer_revenue AS cr
        ON c.customer_key = cr.customer_key
),
customer_tiers AS (
    SELECT
        *,
        NTILE(3) OVER (
            ORDER BY lifetime_value DESC
        ) AS value_group
    FROM customer_values
)
SELECT
    customer_id,
    customer_name,
    lifetime_value,
    CASE value_group
        WHEN 1 THEN 'Gold'
        WHEN 2 THEN 'Silver'
        WHEN 3 THEN 'Bronze'
    END AS customer_tier
FROM customer_tiers
ORDER BY lifetime_value DESC;
-- ============================================================
-- QUERY 4: PAYMENT SUCCESS RATE BY PAYMENT METHOD
-- Business question: Which payment methods have the highest
-- successful transaction rate?
-- Interpretation: Compare successful transactions with
-- all recorded transactions for each payment method.
-- ============================================================
SELECT
    payment_method,
    COUNT(*) AS total_transactions,
    COUNT(*) FILTER (
        WHERE LOWER(TRIM(payment_status)) IN ('successful', 'success')
    ) AS successful_transactions,
    ROUND(
        100.0 * COUNT(*) FILTER (
            WHERE LOWER(TRIM(payment_status)) IN ('successful', 'success')
        ) / NULLIF(COUNT(*), 0),
        2
    ) AS success_rate_percentage
FROM marts.fct_payments
GROUP BY payment_method
ORDER BY success_rate_percentage DESC;
-- ============================================================
-- QUERY 5: NEW VS RETURNING CUSTOMERS BY MONTH
-- Business question: How many customers are new or returning
-- each month based on their completed orders?
-- Interpretation: A new customer makes their first completed
-- order in that month; a returning customer ordered before it.
-- ============================================================
WITH completed_orders AS (
    SELECT
        customer_key,
        order_date,
        DATE_TRUNC('month', order_date)::date AS order_month
    FROM marts.fct_orders
    WHERE LOWER(TRIM(order_status)) IN ('completed', 'complete')
),
first_customer_order AS (
    SELECT
        customer_key,
        MIN(order_month) AS first_order_month
    FROM completed_orders
    GROUP BY customer_key
),
monthly_customer_activity AS (
    SELECT DISTINCT
        customer_key,
        order_month
    FROM completed_orders
)
SELECT
    m.order_month,
    COUNT(*) FILTER (
        WHERE f.first_order_month = m.order_month
    ) AS new_customers,
    COUNT(*) FILTER (
        WHERE f.first_order_month < m.order_month
    ) AS returning_customers,
    COUNT(*) AS total_active_customers
FROM monthly_customer_activity AS m
INNER JOIN first_customer_order AS f
    ON m.customer_key = f.customer_key
GROUP BY m.order_month
ORDER BY m.order_month;
