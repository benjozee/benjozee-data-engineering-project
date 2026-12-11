# Data Engineering Project Architecture

```mermaid
flowchart TD
    A["External PostgreSQL Source Database<br/>Schema: shop"]

    subgraph ING["Python Data Ingestion Pipeline"]
        B["SQLAlchemy Database Connection"]
        C["Pandas Extraction"]
        D["Incremental Extraction<br/>updated_at Watermarks"]
        E["Retry Mechanism<br/>Maximum 3 Attempts"]
        F["Primary Key Upserts"]
        G["Pipeline Run Logging"]
    end

    subgraph WH["PostgreSQL Data Warehouse: retail_dw"]
        H["Staging Schema<br/>7 Source Tables"]
        I["Pipeline Watermarks"]
        J["Pipeline Run Log"]
    end

    subgraph DBT["dbt Transformation Layer"]
        K["7 Staging Models"]
        L["Dimension Models<br/>dim_customers<br/>dim_products<br/>dim_date"]
        M["Incremental Fact Model<br/>fact_order_items"]
        N["dbt Data Quality Tests"]
        O["Product Categories Seed"]
    end

    P["Business Analysis SQL Queries"]
    Q["Business Insights and Reporting"]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> H
    D --> I
    F --> G
    G --> J
    H --> K
    K --> L
    L --> M
    O --> DBT
    M --> N
    M --> P
    P --> Q
    I -.-> D
```