from multiprocessing.dummy import connection
import sys
import time
import logging
from pathlib import Path

import pandas as pd
from sqlalchemy import text
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.exc import SQLAlchemyError

# Add project root to Python path
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.config.database import get_database_engine


# Source tables and their primary keys
TABLES = {
    "customers": "customer_id",
    "addresses": "address_id",
    "categories": "category_id",
    "products": "product_id",
    "orders": "order_id",
    "order_items": "order_item_id",
    "payments": "payment_id",
}

SOURCE_SCHEMA = "shop"
TARGET_SCHEMA = "staging"
CHUNK_SIZE = 1000
MAX_RETRIES = 3

# Create logs directory
LOG_DIR = PROJECT_ROOT / "logs"
LOG_DIR.mkdir(exist_ok=True)

# Configure logging
logging.basicConfig(
    filename=LOG_DIR / "ingestion.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


def prepare_warehouse(warehouse_engine):
    """Create the required warehouse tracking tables."""

    with warehouse_engine.begin() as connection:

        connection.execute(text("""
            CREATE SCHEMA IF NOT EXISTS staging;
        """))

        connection.execute(text("""
            CREATE TABLE IF NOT EXISTS staging.pipeline_watermarks (
                table_name VARCHAR(100) PRIMARY KEY,
                last_updated_at TIMESTAMPTZ
            );
        """))

        connection.execute(text("""
            CREATE TABLE IF NOT EXISTS staging.pipeline_run_log (
                run_id SERIAL PRIMARY KEY,
                table_name VARCHAR(100),
                start_time TIMESTAMPTZ,
                end_time TIMESTAMPTZ,
                rows_loaded BIGINT,
                status VARCHAR(30),
                error_message TEXT
            );
        """))

    print("Warehouse preparation completed.")
    logging.info("Warehouse preparation completed.")


def get_watermark(warehouse_engine, table_name):
    """Retrieve the last successful extraction timestamp."""

    with warehouse_engine.connect() as connection:

        result = connection.execute(
            text("""
                SELECT last_updated_at
                FROM staging.pipeline_watermarks
                WHERE table_name = :table_name
            """),
            {"table_name": table_name}
        ).scalar()

    return result

def extract_table(source_connection, table_name, watermark):
    """Extract new and updated records from the source."""

    if watermark is None:
        query = text(f"""
            SELECT *
            FROM {SOURCE_SCHEMA}."{table_name}"
            ORDER BY updated_at
        """)
        return pd.read_sql_query(query, source_connection)

    query = text(f"""
        SELECT *
        FROM {SOURCE_SCHEMA}."{table_name}"
        WHERE updated_at > :watermark
        ORDER BY updated_at
    """)

    return pd.read_sql_query(
        query,
        source_connection,
        params={"watermark": watermark}
    )


def retry_operation(operation, table_name):
    """Retry a failed operation up to three times."""

    for attempt in range(1, MAX_RETRIES + 1):
        try:
            return operation()

        except Exception as error:
            logging.warning(
                "%s attempt %s failed: %s",
                table_name,
                attempt,
                error
            )

            if attempt == MAX_RETRIES:
                raise

            time.sleep(2)

def load_table(warehouse_engine, table_name, dataframe):
    """Load records into staging using primary-key upserts."""

    if dataframe.empty:
        print(f"No new records for {table_name}.")
        return 0

    primary_key = TABLES[table_name]
    columns = list(dataframe.columns)

    with warehouse_engine.begin() as connection:

        table_exists = connection.execute(text("""
            SELECT EXISTS (
                SELECT 1
                FROM information_schema.tables
                WHERE table_schema = :schema
                AND table_name = :table
            )
        """), {
            "schema": TARGET_SCHEMA,
            "table": table_name
        }).scalar()

        if not table_exists:

            dataframe.head(0).to_sql(
                table_name,
                warehouse_engine,
                schema=TARGET_SCHEMA,
                if_exists="fail",
                index=False
            )

            connection.execute(text(
                f'ALTER TABLE "{TARGET_SCHEMA}"."{table_name}" '
                f'ADD PRIMARY KEY ("{primary_key}")'
            ))

        placeholders = ", ".join(
            f":{column}" for column in columns
        )

        column_names = ", ".join(
            f'"{column}"' for column in columns
        )

        update_columns = [
            column for column in columns
            if column != primary_key
        ]

        update_clause = ", ".join(
            f'"{column}" = EXCLUDED."{column}"'
            for column in update_columns
        )

        statement = text(f"""
            INSERT INTO "{TARGET_SCHEMA}"."{table_name}"
            ({column_names})
            VALUES ({placeholders})
            ON CONFLICT ("{primary_key}")
            DO UPDATE SET {update_clause}
        """)

        dataframe = dataframe.astype(object).where(
            pd.notna(dataframe), None
        )

        records = dataframe.to_dict(orient="records")

        connection.execute(statement, records)

    return len(dataframe)

def process_table(source_engine, warehouse_engine, table_name):
    """Extract, load and track one source table."""

    start_time = pd.Timestamp.now(tz="UTC")
    rows_loaded = 0

    try:
        watermark = get_watermark(
            warehouse_engine, table_name
        )

        def operation():
            with source_engine.connect() as connection:
                return extract_table(
                    connection, table_name, watermark
                )

        print(f"Extracting {table_name}...", flush=True)
        print(f"Extracting {table_name}...", flush=True)

        dataframe = retry_operation(operation, table_name)

        print(
            f"Extraction completed: {len(dataframe)} rows.",
            flush=True
        )

        print(f"Loading {table_name} into warehouse...", flush=True)

        rows_loaded = load_table(
            warehouse_engine, table_name, dataframe
        )

        print(f"Loading completed: {rows_loaded} rows.", flush=True)

        if not dataframe.empty:
            latest_timestamp = dataframe["updated_at"].max()

            with warehouse_engine.begin() as connection:
                connection.execute(text("""
                    INSERT INTO staging.pipeline_watermarks
                    (table_name, last_updated_at)
                    VALUES (:table_name, :timestamp)
                    ON CONFLICT (table_name)
                    DO UPDATE SET last_updated_at =
                    EXCLUDED.last_updated_at
                """), {
                    "table_name": table_name,
                    "timestamp": latest_timestamp
                })

        with warehouse_engine.begin() as connection:
            connection.execute(text("""
                INSERT INTO staging.pipeline_run_log
                (table_name, start_time, end_time,
                 rows_loaded, status)
                VALUES (:table_name, :start_time,
                        NOW(), :rows_loaded, 'SUCCESS')
            """), {
                "table_name": table_name,
                "start_time": start_time,
                "rows_loaded": rows_loaded
            })

        print(f"{table_name}: {rows_loaded} rows loaded.")
        logging.info("%s loaded successfully.", table_name)

    except Exception as error:

        with warehouse_engine.begin() as connection:
            connection.execute(text("""
                INSERT INTO staging.pipeline_run_log
                (table_name, start_time, end_time,
                 rows_loaded, status, error_message)
                VALUES (:table_name, :start_time,
                        NOW(), :rows_loaded, 'FAILED', :error)
            """), {
                "table_name": table_name,
                "start_time": start_time,
                "rows_loaded": rows_loaded,
                "error": str(error)
            })

        logging.exception("Failed to process %s", table_name)
        raise
def main():
    source_engine = get_database_engine("SOURCE_DB")
    warehouse_engine = get_database_engine("WAREHOUSE_DB")

    try:
        prepare_warehouse(warehouse_engine)

        for table_name in TABLES:
            print(f"\nProcessing {table_name}...")

            process_table(
                source_engine,
                warehouse_engine,
                table_name
            )

        print("\nData ingestion completed successfully!")

    finally:
        source_engine.dispose()
        warehouse_engine.dispose()


if __name__ == "__main__":
    main()