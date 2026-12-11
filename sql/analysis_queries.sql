-- =====================================================
-- RETAIL DATA ENGINEERING CAPSTONE
-- BUSINESS ANALYSIS QUERIES
-- =====================================================


-- 1. What is the total revenue generated?

SELECT
    SUM(gross_sales) AS total_gross_sales,
    SUM(discount_amount) AS total_discount,
    SUM(net_sales) AS total_net_sales
FROM analytics.fact_order_items;


-- 2. Which products generate the highest revenue?

SELECT
    p.product_name,
    p.category_name,
    SUM(f.quantity) AS units_sold,
    SUM(f.net_sales) AS total_revenue
FROM analytics.fact_order_items f
JOIN analytics.dim_products p
    ON f.product_id = p.product_id
GROUP BY
    p.product_name,
    p.category_name
ORDER BY total_revenue DESC
LIMIT 10;


-- 3. Which product categories generate the most revenue?

SELECT
    p.category_name,
    SUM(f.quantity) AS units_sold,
    SUM(f.net_sales) AS total_revenue
FROM analytics.fact_order_items f
JOIN analytics.dim_products p
    ON f.product_id = p.product_id
GROUP BY p.category_name
ORDER BY total_revenue DESC;


-- 4. Who are the top 10 customers by spending?

SELECT
    c.customer_id,
    c.first_name,
    c.last_name,
    COUNT(DISTINCT f.order_id) AS total_orders,
    SUM(f.net_sales) AS total_spending
FROM analytics.fact_order_items f
JOIN analytics.dim_customers c
    ON f.customer_id = c.customer_id
GROUP BY
    c.customer_id,
    c.first_name,
    c.last_name
ORDER BY total_spending DESC
LIMIT 10;


-- 5. How does revenue change monthly?

SELECT
    d.year,
    d.month,
    d.month_name,
    SUM(f.net_sales) AS monthly_revenue,
    COUNT(DISTINCT f.order_id) AS total_orders
FROM analytics.fact_order_items f
JOIN analytics.dim_date d
    ON f.order_date = d.date_day
GROUP BY
    d.year,
    d.month,
    d.month_name
ORDER BY
    d.year,
    d.month;