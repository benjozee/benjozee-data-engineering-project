# Data Quality Report

## 1. Overview

Data quality checks were performed during data exploration, ingestion and transformation to ensure the reliability, consistency and accuracy of the retail data warehouse.

The project uses Python, Pandas, PostgreSQL and dbt to validate and maintain data quality throughout the pipeline.

## 2. Source Data Quality Assessment

The original dataset contained:

| Metric | Result |
|---|---:|
| Total records | 541,909 |
| Total columns | 8 |
| Duplicate records identified | 5,268 |
| Unique invoices | 25,900 |
| Unique products | 4,070 |
| Cancelled records | 9,288 |
| Negative quantity records | 10,624 |
| Missing CustomerID values | 135,037 |

### Data Cleaning Actions

- Identified and removed duplicate records.
- Investigated missing customer identifiers.
- Converted CustomerID to a nullable integer type.
- Identified cancelled transactions.
- Examined negative quantities.
- Standardized data types for analysis.

After duplicate removal, the dataset contained 536,641 records.

## 3. Warehouse Data Validation

The ingestion pipeline implements:

- Primary-key-based upserts.
- Incremental extraction using `updated_at` timestamps.
- Watermark tracking.
- Retry handling for failed extraction operations.
- Pipeline execution logging.
- Null handling during database loading.

## 4. dbt Data Quality Testing

The project uses dbt tests to validate transformed warehouse models.

Tests include:

- `unique`: Ensures key columns contain unique values.
- `not_null`: Ensures required key columns are populated.

The following models have key validation tests:

| Model | Tested Key |
|---|---|
| dim_customers | customer_key |
| dim_products | product_key |
| dim_date | date_key |
| fact_order_items | order_item_key |
| fact_order_items | order_id |
| fact_order_items | product_id |

### dbt Build Results

The successful dbt build reported:

- Models: 11
- Data tests: 24
- Successful tests: 24
- Failed tests: 0
- Errors: 0

## 5. Warehouse Record Counts

| Warehouse Model | Records |
|---|---:|
| dim_customers | 310 |
| dim_products | 48 |
| dim_date | 365 |
| fact_order_items | 3,651 |

## 6. Conclusion

The project implements data quality controls at different stages of the data engineering pipeline.

Source data exploration identifies potential data issues, Python ingestion supports reliable data loading, and dbt tests validate the analytical models.

The successful dbt build demonstrates that all configured data tests passed at the time of execution.

Further improvements could include automated monitoring of data freshness, referential integrity tests, accepted-value tests and additional business-rule validations.git status