-- =====================================================
-- QUESTION 4: REGIONAL SALES RANKING
-- =====================================================
WITH regional_sales AS (
    SELECT
        c.region,
        SUM(o.total_amount) AS total_sales
    FROM sql_capstone.orders o
    JOIN sql_capstone.customers c
        ON o.customer_id = c.customer_id
    WHERE o.order_status = 'Completed'
    GROUP BY c.region
),
ranked_regions AS (
    SELECT
        region,
        total_sales,
        RANK() OVER (
            ORDER BY total_sales DESC
        ) AS sales_rank
    FROM regional_sales
)
SELECT
    region,
    ROUND(total_sales, 2) AS total_sales,
    sales_rank
FROM ranked_regions
ORDER BY sales_rank;
-- ACTUAL RESULTS:
-- Rank 1: Accra | 521,590,675.19
-- Rank 2: Lagos | 466,903,695.80
-- Rank 3: Abuja | 410,006,856.52
-- Rank 4: London | 346,007,257.55
-- Rank 5: Nairobi | 332,300,805.30
-- Rank 6: Manchester | 327,483,138.93
--
-- Second-ranked region: Lagos
-- Second-ranked regional sales: 466,903,695.80
