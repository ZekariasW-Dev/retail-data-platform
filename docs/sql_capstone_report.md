# SQL Data Engineering Capstone Project
## 1. Project Overview
This project implements a retail sales analysis workflow using PostgreSQL.
The CSV-based SQL capstone is integrated into the existing retail-data-platform repository using a dedicated PostgreSQL schema named `sql_capstone`.
## 2. Dataset
Three CSV files were imported into PostgreSQL:
| Dataset | Rows | Columns |
|---|---:|---:|
| Customers | 150 | 5 |
| Products | 20 | 4 |
| Orders | 6,000 | 10 |
The original CSV files are stored locally in `data/csv_capstone/` and excluded from Git.
## 3. Database Design
Schema: `sql_capstone`
Tables:
- customers
- products
- orders
Primary keys:
- customers.customer_id
- products.product_id
- orders.order_id
Foreign keys:
- orders.customer_id references customers.customer_id
- orders.product_id references products.product_id
Data validation confirmed zero invalid customer references and zero invalid product references.
## 4. SQL Analysis Results
### Question 1: Completed Online Sales
Conditions:
- Completed orders
- Lagos or Abuja
- Web or Mobile sales channels
- January 1 to June 30, 2026
Results:
- Total sales: 118,392,967.67
- Qualifying orders: 303
### Question 2: Customer-Level Sales Analysis
Results:
- Qualifying customers: 150
- Highest customer spending: 32,870,570.67
- Highest-spending customer: Grace Wilson
- Customer ID: 1011
- Completed orders: 40
Spending categories:
- High: greater than 1,500,000
- Medium: 500,000 to 1,500,000
- Low: below 500,000
### Question 3: Average Order Value by Category
| Category | Completed Orders | Average Order Value |
|---|---:|---:|
| Technology | 2,186 | 717,582.74 |
| Furniture | 1,312 | 525,573.69 |
| Accessories | 1,287 | 103,454.11 |
| Office Supplies | 499 | 25,968.80 |
Highest average order value: Technology.
### Question 4: Regional Sales Ranking
| Rank | Region | Total Sales |
|---:|---|---:|
| 1 | Accra | 521,590,675.19 |
| 2 | Lagos | 466,903,695.80 |
| 3 | Abuja | 410,006,856.52 |
| 4 | London | 346,007,257.55 |
| 5 | Nairobi | 332,300,805.30 |
| 6 | Manchester | 327,483,138.93 |
Second-ranked region: Lagos.
Second-ranked regional sales: 466,903,695.80.
### Question 5: Completed Sales View and Top Product
View: `sql_capstone.vw_completed_sales`
Results:
- Completed sales records: 5,284
- Highest-revenue product: Laptop
- Category: Technology
- Quantity sold: 907
- Total completed sales: 735,268,212.72
## 5. Additional Database Objects
### Index
Created `idx_orders_customer_id` on `sql_capstone.orders(customer_id)`.
### Transaction
Demonstrated an UPDATE inside a transaction and used ROLLBACK to restore the original customer region.
Verified original value: customer 1001, Accra.
### Function
Created `sql_capstone.fn_customer_order_summary(p_customer_id)`.
Tested with customer ID 1011:
- Customer: Grace Wilson
- Total orders: 44
- Completed orders: 40
- Completed spending: 32,870,570.67
## 6. SQL Concepts Demonstrated
- SELECT, JOIN, WHERE
- GROUP BY and aggregate functions
- CASE expressions
- Common Table Expressions (CTEs)
- Window functions and RANK()
- Views
- Indexes
- Primary and foreign keys
- Transactions and ROLLBACK
- PostgreSQL functions
- Data validation
## 7. Reproduction
1. Create or connect to a PostgreSQL database.
2. Run `01_create_tables.sql`.
3. Import the three CSV files into the corresponding tables using pgAdmin.
4. Execute the question SQL files in order.
5. Execute `07_index_transaction_function.sql`.
The CSV files are intentionally excluded from version control. Obtain the original datasets separately before reproducing the import.
## 8. SQL Script Directory
See `sql/csv_capstone/` for the complete SQL implementation.
