# Retail Data Engineering Project

## Project Overview

This project implements an end-to-end data engineering pipeline for a retail business. It extracts data from a PostgreSQL source database, loads it into a local data warehouse, and transforms it into structured analytical models using dbt.

The objective is to build a reliable and scalable data pipeline that supports retail business analysis and reporting.

## Project Objectives

- Extract data from a PostgreSQL source database.
- Load data into a PostgreSQL data warehouse.
- Implement incremental data extraction.
- Transform raw data into clean, structured analytical models.
- Build a dimensional data warehouse using a star schema.
- Apply data quality tests to ensure data reliability.
- Document data models and their relationships using dbt.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Data extraction and pipeline development |
| PostgreSQL | Source database and data warehouse |
| SQL | Data transformation and querying |
| dbt | Data modelling and testing |
| Pandas | Data manipulation and exploration |
| SQLAlchemy | Database connectivity |
| Git & GitHub | Version control |
| VS Code | Development environment |

## Project Architecture

The pipeline follows this workflow:

1. **Data Extraction:** Extracts retail data from the PostgreSQL source database.
2. **Data Loading:** Loads extracted records into the local PostgreSQL data warehouse.
3. **Data Staging:** Cleans and standardizes source data using dbt staging models.
4. **Data Transformation:** Builds analytical dimensions and fact tables.
5. **Data Testing:** Applies data quality tests to validate the transformed data.
6. **Documentation:** Generates dbt documentation showing models, sources, and dependencies.

## Data Sources

The project uses seven source tables:

- Customers
- Addresses
- Categories
- Products
- Orders
- Order Items
- Payments

## Data Warehouse Models

The dbt project contains 11 models.

### Staging Models

Seven staging models prepare and standardize source data:

- `stg_customers`
- `stg_addresses`
- `stg_categories`
- `stg_products`
- `stg_orders`
- `stg_order_items`
- `stg_payments`

### Dimension Models

- `dim_customers`
- `dim_products`
- `dim_date`

### Fact Model

- `fact_order_items`

The fact model calculates gross sales, discount amounts, and net sales.

## Incremental Processing

The project implements incremental processing in the `fact_order_items` model using dbt's incremental materialization and the `delete+insert` strategy.

This approach processes eligible records based on their update timestamps while using `order_item_id` as the unique key.

## Data Quality Testing

The project includes 24 dbt data quality tests covering:

- Uniqueness
- Not-null constraints
- Primary key validation
- Model data integrity

Latest successful dbt build:

- Models: 11
- Sources: 7
- Data tests: 24
- Tests passed: 24

## Running the Project

Activate the project environment:

```bash
conda activate retail_de
```

Navigate to the project directory:

```bash
cd benjozee-data-engineering-project
```

Run dbt models:

```bash
dbt run --project-dir dbt_project
```

Run data tests:

```bash
dbt test --project-dir dbt_project
```

Run the complete build:

```bash
dbt build --project-dir dbt_project
```

Generate dbt documentation:

```bash
dbt docs generate --project-dir dbt_project
```

Serve the documentation locally:

```bash
dbt docs serve --project-dir dbt_project
```

## Repository Structure

```text
benjozee-data-engineering-project/
│
├── dbt_project/
│   ├── models/
│   │   ├── staging/
│   │   └── marts/
│   ├── dbt_project.yml
│   └── ...
│
├── ingestion/
├── src/
├── sql/
├── tests/
├── docs/
├── logs/
├── data/
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Author

**Group 91**
**Benjamin Irimiya**


Data Engineering Capstone Project.