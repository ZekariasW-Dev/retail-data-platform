import os
import time
import logging
from datetime import datetime, timezone
from database.source_connection import get_source_connection
from database.connection import get_connection
BATCH_SIZE = 500
MAX_RETRIES = 3
PIPELINE_NAME = "extract_customers"
os.makedirs("logs", exist_ok=True)
logging.basicConfig(
    filename="logs/extraction.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)
def connect_with_retry(connection_function, database_name):
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            connection = connection_function()
            logging.info("%s connection successful.", database_name)
            return connection
        except Exception as error:
            logging.warning(
                "%s connection attempt %s failed: %s",
                database_name, attempt, error
            )
            if attempt == MAX_RETRIES:
                raise
            time.sleep(2 ** attempt)
def extract_customers():
    start_time = datetime.now(timezone.utc)
    total_rows = 0
    logging.info("Customers extraction started.")
    try:
        with connect_with_retry(get_connection, "Warehouse") as warehouse_connection:
            with warehouse_connection.cursor() as cursor:
                cursor.execute("CREATE SCHEMA IF NOT EXISTS raw;")
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS raw.etl_watermarks (
                        pipeline_name TEXT PRIMARY KEY,
                        last_successful_updated_at TIMESTAMPTZ
                    );
                """)
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS raw.customers (
                        customer_id BIGINT PRIMARY KEY,
                        first_name TEXT NOT NULL,
                        last_name TEXT NOT NULL,
                        email TEXT,
                        phone TEXT,
                        signup_date DATE NOT NULL,
                        is_active BOOLEAN NOT NULL,
                        created_at TIMESTAMPTZ NOT NULL,
                        updated_at TIMESTAMPTZ NOT NULL
                    );
                """)
                cursor.execute("""
                    SELECT last_successful_updated_at
                    FROM raw.etl_watermarks
                    WHERE pipeline_name = %s;
                """, (PIPELINE_NAME,))
                watermark_row = cursor.fetchone()
                last_watermark = watermark_row[0] if watermark_row else None
            with connect_with_retry(get_source_connection, "Source") as source_connection:
                with source_connection.cursor() as cursor:
                    cursor.execute("""
                        SELECT MAX(updated_at)
                        FROM shop.customers;
                    """)
                    upper_watermark = cursor.fetchone()[0]
                if upper_watermark is None:
                    print("No source customers found.")
                    logging.info("No source customers found.")
                    return
                query = """
                    SELECT
                        customer_id, first_name, last_name, email,
                        phone, signup_date, is_active, created_at, updated_at
                    FROM shop.customers
                    WHERE updated_at <= %s
                """
                parameters = [upper_watermark]
                if last_watermark is not None:
                    query += " AND updated_at >= %s"
                    parameters.append(last_watermark)
                query += " ORDER BY updated_at, customer_id"
                with source_connection.cursor(name="customers_stream") as stream:
                    stream.execute(query, parameters)
                    while True:
                        customers = stream.fetchmany(BATCH_SIZE)
                        if not customers:
                            break
                        with warehouse_connection.cursor() as cursor:
                            cursor.executemany("""
                                INSERT INTO raw.customers (
                                    customer_id, first_name, last_name, email,
                                    phone, signup_date, is_active, created_at, updated_at
                                )
                                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                                ON CONFLICT (customer_id)
                                DO UPDATE SET
                                    first_name = EXCLUDED.first_name,
                                    last_name = EXCLUDED.last_name,
                                    email = EXCLUDED.email,
                                    phone = EXCLUDED.phone,
                                    signup_date = EXCLUDED.signup_date,
                                    is_active = EXCLUDED.is_active,
                                    created_at = EXCLUDED.created_at,
                                    updated_at = EXCLUDED.updated_at
                                WHERE raw.customers.updated_at <= EXCLUDED.updated_at;
                            """, customers)
                        total_rows += len(customers)
                        logging.info("Loaded customer batch: %s rows.", len(customers))
            with warehouse_connection.cursor() as cursor:
                cursor.execute("""
                    INSERT INTO raw.etl_watermarks (
                        pipeline_name, last_successful_updated_at
                    )
                    VALUES (%s, %s)
                    ON CONFLICT (pipeline_name)
                    DO UPDATE SET last_successful_updated_at = GREATEST(
                        raw.etl_watermarks.last_successful_updated_at,
                        EXCLUDED.last_successful_updated_at
                    );
                """, (PIPELINE_NAME, upper_watermark))
        duration = (datetime.now(timezone.utc) - start_time).total_seconds()
        logging.info(
            "Customers extraction completed. Rows: %s. Duration: %.2f seconds.",
            total_rows, duration
        )
        print("Customers extraction completed successfully.")
        print(f"Rows processed: {total_rows}")
        print(f"Watermark: {upper_watermark}")
        print(f"Duration: {duration:.2f} seconds")
    except Exception as error:
        logging.exception("Customers extraction failed: %s", error)
        print("Customers extraction failed. Check logs/extraction.log.")
        raise
if __name__ == "__main__":
    extract_customers()
