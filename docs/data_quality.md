# Data Quality Report
## 1. Overview
This report describes the data quality checks and cleaning transformations performed for the Online Retail Data Platform.
The source is a PostgreSQL database hosted on Supabase, using the `shop` schema. Data is extracted into a local PostgreSQL warehouse and transformed using dbt.
## 2. Source Table Volumes
| Source table | Rows |
|---|---:|
| categories | 8 |
| customers | 310 |
| addresses | 465 |
| products | 48 |
| orders | 1,500 |
| order_items | 3,651 |
| payments | 1,583 |
| Total | 7,565 |
## 3. Data Quality Issues and Handling
### 3.1 Inconsistent Order Statuses
The source contained inconsistent order status representations, including `completed`, `Completed`, and `COMPLETE`.
The `stg_orders` model standardizes these values to lowercase and maps the observed completion variants to `completed`.
### 3.2 Inconsistent Text Formatting
The staging models trim relevant text fields. Customer email addresses are also converted to lowercase in `stg_customers`.
### 3.3 Payment Method and Status Standardization
The `stg_payments` model standardizes payment methods and statuses using trimming and lowercase conversion.
Observed payment methods:
- card
- bank_transfer
- ussd
- wallet
- pay_on_delivery
Observed payment statuses:
- successful
- failed
- pending
- refunded
### 3.4 Missing Optional Values
Some optional source attributes include customer email, customer phone, postal code, product cost price, and payment transaction reference.
These values are retained as nullable values rather than replaced with invented data.
### 3.5 Source Relationships
Logical relationship checks were performed for the identified source relationships. The checks previously reported zero orphan records for the relationships examined.
The warehouse also uses dbt relationship tests to validate modeled relationships.
## 4. dbt Data Quality Tests
The project includes:
- not_null tests
- unique tests
- relationships tests
- accepted_values tests
The staging and marts test runs completed with 54 passing tests and no failures after removing unused example models.
Additional tests were added for the `payment_method_groups` seed.
## 5. Warehouse Transformations
| Model | Transformation |
|---|---|
| stg_customers | Trims fields and lowercases email |
| stg_categories | Trims category name |
| stg_products | Trims SKU and product name |
| stg_addresses | Trims address text fields |
| stg_orders | Standardizes order statuses |
| stg_order_items | Selects standardized order item fields |
| stg_payments | Standardizes payment methods and statuses |
## 6. Incremental Processing
The `fct_order_items` model uses dbt incremental materialization with `order_item_id` as its unique key and a delete-and-insert strategy.
The model uses `updated_at` to identify records for processing.
If many rows share the maximum timestamp, the incremental filter may reprocess those rows during subsequent runs.
## 7. Revenue Definitions
- Monthly revenue and customer lifetime value use completed orders' `order_total`.
- Product ranking uses `gross_line_amount`, calculated as quantity multiplied by unit price, before discounts.
Therefore, product ranking uses gross revenue rather than net revenue after discounts.
## 8. Limitations and Future Improvements
- Implement and verify persistent extraction watermarks.
- Verify chunked extraction for the large `order_items` table.
- Add and verify extraction retry handling and run logging.
- Monitor changes to source records and timestamps.
- Consider historical tracking for changing customer addresses and product prices.
- Add automated pipeline failure and recovery tests.
## 9. Conclusion
The project establishes a separate analytical warehouse, standardizes source data through dbt staging models, builds dimensional marts, and applies automated data quality tests.
The report distinguishes implemented transformations from reliability improvements that still require verification.