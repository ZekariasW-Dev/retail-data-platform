# Online Retail Data Platform
## 1. Project Overview
The Online Retail Data Platform is a data engineering capstone project that extracts transactional data from a Supabase PostgreSQL database, loads it into a separate PostgreSQL data warehouse, and transforms it into an analytical star schema using dbt.
The platform supports business analysis through clean fact and dimension tables.
## 2. Architecture
```mermaid
flowchart TD
    A["Supabase PostgreSQL<br/>shop schema"] --> B["Python Extraction Pipeline"]
    B --> C["PostgreSQL Warehouse<br/>raw schema"]
    C --> D["dbt Staging Models"]
    D --> E["dbt Marts"]
    E --> F["Fact Tables and Dimensions"]
    F --> G["SQL Business Analysis"]
```
### Technology Stack
- Python
- PostgreSQL
- Supabase
- Psycopg
- dbt Core
- dbt-postgres
- Git and GitHub
## 3. Source Tables
The pipeline extracts seven source tables:
| Table | Source rows |
|---|---:|
| categories | 8 |
| customers | 310 |
| addresses | 465 |
| products | 48 |
| orders | 1,500 |
| order_items | 3,651 |
| payments | 1,583 |
| **Total** | **7,565** |
The source database is read-only. All warehouse writes happen in the local PostgreSQL database.
## 4. Data Warehouse Design
The warehouse uses three layers:
1. **Raw:** Source data copied into the warehouse.
2. **Staging:** dbt models clean and standardize source data.
3. **Marts:** Analytical fact and dimension tables.
### Fact tables
| Fact table | Grain |
|---|---|
| fct_orders | One row per order |
| fct_order_items | One row per order item |
| fct_payments | One row per payment |
### Dimension tables
- dim_customers
- dim_categories
- dim_products
- dim_addresses
### Design decisions
- Separate transactional data from analytical reporting.
- Use surrogate keys in dimension tables.
- Keep orders, order items, and payments in separate fact tables because they represent different business events and grains.
- Use a dbt seed to classify payment methods.
- Use incremental materialization for the order-item fact model.
### Warehouse ERD
See [Warehouse ERD](docs/warehouse_erd.md).
```mermaid
erDiagram
    DIM_CUSTOMERS ||--o{ FCT_ORDERS : places
    DIM_CUSTOMERS ||--o{ FCT_ORDER_ITEMS : purchases
    DIM_PRODUCTS ||--o{ FCT_ORDER_ITEMS : contains
    DIM_CUSTOMERS ||--o{ FCT_PAYMENTS : makes
    DIM_CATEGORIES ||--o{ DIM_PRODUCTS : classifies
    DIM_CUSTOMERS ||--o{ DIM_ADDRESSES : has
```
## 5. Project Structure
```text
retail-data-platform/
├── README.md
├── .env.example
├── .gitignore
├── requirements.txt
├── docs/
│   ├── warehouse_erd.md
│   ├── data_quality.md
│   └── dbt_lineage.png
├── logs/
├── sql/
│   └── analysis_queries.sql
├── src/
│   ├── database/
│   ├── main.py
│   ├── extract_categories.py
│   ├── extract_products.py
│   ├── extract_customers.py
│   ├── extract_addresses.py
│   ├── extract_orders.py
│   ├── extract_order_items.py
│   └── extract_payments.py
└── dbt_project/
    └── retail_analytics/
        ├── models/
        ├── seeds/
        ├── tests/
        └── dbt_project.yml
```
## 6. Setup Instructions
### Prerequisites
- Python 3.12
- PostgreSQL
- Git
- Access to the Supabase source database
### Clone the repository
```powershell
git clone https://github.com/ZekariasW-Dev/retail-data-platform.git
cd retail-data-platform
```
### Create and activate the Python environment
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```
### Install dependencies
```powershell
pip install -r requirements.txt
```
### Configure environment variables
Create a local `.env` file using `.env.example`:
```powershell
Copy-Item .env.example .env
```
Fill in the required source and warehouse PostgreSQL connection settings locally.
Never commit `.env` or expose database passwords.
## 7. Run the Python Extraction Pipeline
From the project root, activate `.venv` and run:
```powershell
python src/main.py
```
The main pipeline executes the seven extraction scripts sequentially:
1. Categories
2. Products
3. Customers
4. Addresses
5. Orders
6. Order items
7. Payments
The extraction scripts use full-load or incremental processing according to the table and its size or change behavior.
Incremental scripts use `updated_at` watermarks. Order items are read in batches. Upserts help prevent duplicate records on reruns.
Extraction logging is written to:
```text
logs/extraction.log
```
## 8. Run dbt Transformations
The dbt project is located at:
```text
dbt_project/retail_analytics
```
Activate the dbt environment from the repository root:
```powershell
.\.venv-dbt\Scripts\Activate.ps1
```
Navigate to the dbt project:
```powershell
cd dbt_project/retail_analytics
```
Run transformations:
```powershell
dbt run
```
Run data quality tests:
```powershell
dbt test
```
Generate dbt documentation:
```powershell
dbt docs generate
```
The dbt profile must be configured locally in `~/.dbt/profiles.yml`.
## 9. dbt Models and Tests
The dbt project includes:
- Source declarations for the raw tables.
- Staging models for standardization and cleaning.
- Four dimension models.
- Three fact models.
- An incremental fact model.
- A payment method classification seed.
- Tests covering uniqueness, non-null values, relationships, and accepted values.
The previously verified test run completed with 57 passing tests.
The lineage screenshot is available at:
`docs/dbt_lineage.png`
## 10. SQL Business Analysis
The project includes five business analyses in `sql/analysis_queries.sql`:
1. Monthly revenue compared with the previous month using CTEs and LAG.
2. Top five products by category using window-function ranking.
3. Customer lifetime value and Gold, Silver, and Bronze tiers.
4. Payment success rate by payment method.
5. New versus returning customers by month.
These analyses use the analytical warehouse models.
## 11. Data Quality
The staging models standardize inconsistent order statuses, payment methods, payment statuses, and text formatting.
Optional missing source attributes are retained as nullable values instead of being replaced with invented data.
See [Data Quality Report](docs/data_quality.md) for the detailed checks and transformations.
## 12. Reliability and Limitations
- The source database is accessed in read-only mode.
- Incremental extraction uses timestamps and persistent watermarks in the warehouse.
- Upserts support idempotent loading.
- Order-item extraction uses batching.
- Retry and logging logic is included in the upgraded extraction scripts.
- The extraction pipeline stops if an individual script fails.
A controlled failure-and-recovery demonstration was completed and documented in the data quality report.
## 13. Author
**Zekarias Woreket**
Online Retail Data Platform — Data Engineering Capstone Project.

## 14. SQL Data Engineering Capstone
In addition to the main retail data pipeline, this repository includes a CSV-based SQL Data Engineering Capstone implemented in PostgreSQL.
The implementation is organized in a separate schema named `sql_capstone` inside the existing `retail_warehouse` database.
### Dataset
| Dataset | Records |
|---|---:|
| Customers | 150 |
| Products | 20 |
| Orders | 6,000 |
| **Total** | **6,170** |
The original CSV files are excluded from Git using `.gitignore`.
### Database Design
Three relational tables were created:
- `sql_capstone.customers`
- `sql_capstone.products`
- `sql_capstone.orders`
Primary keys and foreign-key relationships enforce data integrity between customers, products, and orders.
### SQL Analysis
Five business questions were implemented:
1. Completed online sales by region, sales channel, and date.
2. Customer-level spending analysis and customer classification using CASE.
3. Average order value by product category.
4. Regional sales ranking using the RANK() window function.
5. Completed sales analysis using a PostgreSQL view and identification of the highest-revenue product.
### Key Findings
| Analysis | Result |
|---|---|
| Q1 completed sales | 118,392,967.67 |
| Q1 qualifying orders | 303 |
| Q2 qualifying customers | 150 |
| Highest-spending customer | Grace Wilson |
| Highest-spending customer total | 32,870,570.67 |
| Highest average order value category | Technology |
| Second-ranked sales region | Lagos |
| Completed sales view records | 5,284 |
| Highest-revenue product | Laptop |
| Laptop completed sales | 735,268,212.72 |
### Additional PostgreSQL Features
- View: `sql_capstone.vw_completed_sales`
- Index: `idx_orders_customer_id`
- Transaction demonstration using UPDATE and ROLLBACK.
- Function: `sql_capstone.fn_customer_order_summary(p_customer_id)`.
### SQL Scripts
The complete implementation is available in:
`sql/csv_capstone/`
| File | Description |
|---|---|
| `01_create_tables.sql` | Table creation and relationships |
| `02_question_1.sql` | Completed online sales |
| `03_question_2.sql` | Customer spending analysis |
| `04_question_3.sql` | Category average order value |
| `05_question_4.sql` | Regional sales ranking |
| `06_question_5.sql` | Completed sales view and top product |
| `07_index_transaction_function.sql` | Index, transaction, and function |
See the [SQL Capstone Report](docs/sql_capstone_report.md) for detailed results and reproduction instructions.
### Reproduction
1. Connect to the PostgreSQL database.
2. Create the `sql_capstone` schema if it does not already exist.
3. Execute `01_create_tables.sql`.
4. Import the three CSV datasets into their corresponding tables.
5. Execute the analysis scripts.
6. Execute the database-object script.
The CSV datasets must be obtained separately because they are intentionally excluded from version control.
