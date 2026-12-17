-- =====================================================
-- SQL DATA ENGINEERING CAPSTONE
-- Database: retail_warehouse
-- Schema: sql_capstone
-- Step 1: Create schema and tables
-- =====================================================
CREATE SCHEMA IF NOT EXISTS sql_capstone;
-- 1. Customers table
CREATE TABLE IF NOT EXISTS sql_capstone.customers (
    customer_id INTEGER PRIMARY KEY,
    customer_name VARCHAR(100) NOT NULL,
    region VARCHAR(50),
    segment VARCHAR(50),
    signup_date DATE
);
-- 2. Products table
CREATE TABLE IF NOT EXISTS sql_capstone.products (
    product_id INTEGER PRIMARY KEY,
    product_name VARCHAR(100) NOT NULL,
    category VARCHAR(100),
    unit_price NUMERIC(14, 2)
);
-- 3. Orders table
CREATE TABLE IF NOT EXISTS sql_capstone.orders (
    order_id INTEGER PRIMARY KEY,
    order_date DATE,
    customer_id INTEGER NOT NULL,
    product_id INTEGER NOT NULL,
    quantity INTEGER,
    unit_price NUMERIC(14, 2),
    discount_rate NUMERIC(5, 4),
    total_amount NUMERIC(14, 2),
    order_status VARCHAR(30),
    sales_channel VARCHAR(30),
    CONSTRAINT fk_orders_customer
        FOREIGN KEY (customer_id)
        REFERENCES sql_capstone.customers(customer_id),
    CONSTRAINT fk_orders_product
        FOREIGN KEY (product_id)
        REFERENCES sql_capstone.products(product_id)
);
