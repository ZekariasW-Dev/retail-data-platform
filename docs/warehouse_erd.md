# Retail Data Warehouse ERD

## 1. Overview

The Online Retail Data Platform uses a dimensional star-schema design. The staging layer contains cleaned source data, while the marts layer contains dimensions and fact tables for analytics.

## 2. Entity Relationship Diagram

```mermaid
erDiagram
    DIM_CUSTOMERS ||--o{ FCT_ORDERS : places
    DIM_CUSTOMERS ||--o{ FCT_ORDER_ITEMS : purchases
    DIM_PRODUCTS ||--o{ FCT_ORDER_ITEMS : contains
    DIM_CUSTOMERS ||--o{ FCT_PAYMENTS : makes
    DIM_CATEGORIES ||--o{ DIM_PRODUCTS : classifies
    DIM_CUSTOMERS ||--o{ DIM_ADDRESSES : has

```

## 3. Fact Tables and Their Grain

| Fact table | Grain |
|---|---|
| fct_orders | One row per order |
| fct_order_items | One row per order item |
| fct_payments | One row per payment |

## 4. Dimension Tables

- **dim_customers:** Customer information.
- **dim_categories:** Product category information.
- **dim_products:** Product information and category association.
- **dim_addresses:** Customer address information.

## 5. Design Decisions

1. Source data is separated from the analytical warehouse.
2. Staging models clean and standardize source data.
3. Dimension tables use surrogate keys.
4. Separate fact tables represent orders, order items, and payments.
5. Payment methods are classified using a dbt seed.
6. The order-item fact model uses incremental materialization.
