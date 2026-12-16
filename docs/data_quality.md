# Data Quality Report

## 1. Overview

This report documents the data quality checks and transformations performed for the Online Retail Data Platform.

## 2. Source Data Summary

| Source Table | Row Count |
|---|---:|
| categories | 8 |
| customers | 310 |
| addresses | 465 |
| products | 48 |
| orders | 1,500 |
| order_items | 3,651 |
| payments | 1,583 |
| **Total** | **7,565** |

## 3. Data Quality Issues Identified

- Inconsistent order status capitalization.
- Text fields requiring whitespace trimming.
- Customer emails requiring lowercase normalization.
- Inconsistent payment methods and statuses.
- Optional fields containing null values.

## 4. Data Cleaning and Transformation

The dbt staging models standardize order statuses, trim text, normalize email addresses, standardize payment values, and preserve valid nullable fields.

## 5. Relationship and Integrity Checks

Relationship checks were performed for relevant customer, product, order, category, and payment relationships. The checks identified zero null or orphaned references in the relationships examined.

## 6. dbt Testing Results

The latest verified dbt test results were:

| Result | Count |
|---|---:|
| Passing | 57 |
| Failing | 0 |
| Warning | 0 |
| Error | 0 |

Tests include `not_null`, `unique`, `relationships`, and `accepted_values`.

## 7. Extraction and Pipeline Reliability

The extraction pipeline implements:

- Incremental extraction using `updated_at` watermarks for applicable tables.
- Persistent watermark records in `raw.etl_watermarks`.
- Batched extraction using `fetchmany()` for large datasets, including `order_items`.
- Upsert operations to support safe repeated extraction.
- Connection retry handling with a maximum of three attempts.
- Logging in `logs/extraction.log`.
- Sequential orchestration through `src/main.py`.

The pipeline was successfully executed using `python .\src\main.py`.

## 8. Remaining Limitations and Future Improvements

- Perform and document a controlled failure-and-recovery demonstration.
- Add automated tests for extraction failure and recovery.
- Monitor source data changes and watermark behavior.
- Consider historical tracking for dimension records where required.
- Expand data quality checks as the project grows.

## 9. Conclusion

The project implements data cleaning, relationship validation, dbt testing, incremental extraction, batching, retry handling, and logging. The latest verified dbt run completed with 57 passing tests and no failures, warnings, or errors.## 9. Failure and Recovery Demonstration
A controlled connection failure was simulated by temporarily setting an invalid source database hostname in the PowerShell session.
Observed results:
- The first extraction attempt failed to resolve the invalid hostname.
- The retry mechanism made three connection attempts.
- The extraction failure was recorded in logs/extraction.log.
- The temporary environment variable was removed to restore the original .env configuration.
- The next extraction attempt connected successfully and processed 10 rows.
This demonstration confirms that connection failures are logged, retries are attempted, and the extraction process can recover after connectivity is restored.
## 10. Conclusion
The project implements data cleaning, relationship validation, dbt testing, incremental extraction, batching, retry handling, logging, and pipeline orchestration. The latest verified dbt run completed with 57 passing tests and no failures, warnings, or errors.
