# Data Warehouse Entity Relationship Diagram

This diagram illustrates the logical relationships between the fact table and dimension tables in the analytical warehouse.

```mermaid
erDiagram

    DIM_CUSTOMERS {
        bigint customer_key PK
        bigint customer_id UK
        varchar first_name
        varchar last_name
        varchar email
        varchar phone
        date signup_date
        boolean is_active
        timestamp created_at
        timestamp updated_at
    }

    DIM_PRODUCTS {
        bigint product_key PK
        bigint product_id UK
        bigint category_id
        varchar sku
        varchar product_name
        varchar category_name
        numeric unit_price
        numeric cost_price
        numeric profit_margin
        boolean is_active
    }

    DIM_DATE {
        bigint date_key PK
        date date_day UK
        integer year
        integer quarter
        integer month
        varchar month_name
        integer day
        integer day_of_week
        varchar day_name
        boolean is_weekend
    }

    FACT_ORDER_ITEMS {
        bigint order_item_key PK
        bigint order_item_id UK
        bigint order_id
        bigint customer_id FK
        bigint product_id FK
        date order_date FK
        integer quantity
        numeric unit_price
        numeric discount_pct
        numeric gross_sales
        numeric discount_amount
        numeric net_sales
        varchar order_status
        timestamp created_at
        timestamp updated_at
    }

    DIM_CUSTOMERS ||--o{ FACT_ORDER_ITEMS : "customer_id"
    DIM_PRODUCTS ||--o{ FACT_ORDER_ITEMS : "product_id"
    DIM_DATE ||--o{ FACT_ORDER_ITEMS : "date_day / order_date"
```

## Model Description

### Dimension Tables
- `dim_customers`: Stores customer information.
- `dim_products`: Stores product and category information.
- `dim_date`: Provides calendar attributes for date-based analysis.

### Fact Table
- `fact_order_items`: Stores order-level product transactions, quantities, prices, discounts and sales measures.

### Relationships
- Customer transactions are associated through `customer_id`.
- Product transactions are associated through `product_id`.
- Transaction dates are associated through `order_date`.

**Note:** These are logical relationships based on matching columns. The current fact model does not contain the dimension surrogate keys as physical foreign-key columns.

**Date coverage:** The current date dimension covers January 1 to December 31, 2026.