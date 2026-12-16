import os
import time
import logging
from datetime import datetime, timezone
from database.source_connection import get_source_connection
from database.connection import get_connection
BATCH_SIZE = 500
MAX_RETRIES = 3
PIPELINE_NAME = "extract_products"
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
def extract_products():
    start_time = datetime.now(timezone.utc)
    total_rows = 0
    logging.info("Products extraction started.")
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
                    CREATE TABLE IF NOT EXISTS raw.products (
                        product_id BIGINT PRIMARY KEY,
                        category_id INTEGER NOT NULL,
                        sku TEXT NOT NULL,
                        product_name TEXT NOT NULL,
                        unit_price NUMERIC NOT NULL,
                        cost_price NUMERIC,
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
                        FROM shop.products;
                    """)
                    upper_watermark = cursor.fetchone()[0]
                if upper_watermark is None:
                    print("No source products found.")
                    logging.info("No source products found.")
                    return
                query = """
                    SELECT
                        product_id, category_id, sku, product_name,
                        unit_price, cost_price, is_active, created_at, updated_at
                    FROM shop.products
                    WHERE updated_at <= %s
                """
                parameters = [upper_watermark]
                if last_watermark is not None:
                    query += " AND updated_at >= %s"
                    parameters.append(last_watermark)
                query += " ORDER BY updated_at, product_id"
                with source_connection.cursor(name="products_stream") as stream:
                    stream.execute(query, parameters)
                    while True:
                        products = stream.fetchmany(BATCH_SIZE)
                        if not products:
                            break
                        with warehouse_connection.cursor() as cursor:
                            cursor.executemany("""
                                INSERT INTO raw.products (
                                    product_id, category_id, sku, product_name,
                                    unit_price, cost_price, is_active,
                                    created_at, updated_at
                                )
                                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                                ON CONFLICT (product_id)
                                DO UPDATE SET
                                    category_id = EXCLUDED.category_id,
                                    sku = EXCLUDED.sku,
                                    product_name = EXCLUDED.product_name,
                                    unit_price = EXCLUDED.unit_price,
                                    cost_price = EXCLUDED.cost_price,
                                    is_active = EXCLUDED.is_active,
                                    created_at = EXCLUDED.created_at,
                                    updated_at = EXCLUDED.updated_at
                                WHERE raw.products.updated_at <= EXCLUDED.updated_at;
                            """, products)
                        total_rows += len(products)
                        logging.info("Loaded product batch: %s rows.", len(products))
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
            "Products extraction completed. Rows: %s. Duration: %.2f seconds.",
            total_rows, duration
        )
        print("Products extraction completed successfully.")
        print(f"Rows processed: {total_rows}")
        print(f"Watermark: {upper_watermark}")
        print(f"Duration: {duration:.2f} seconds")
    except Exception as error:
        logging.exception("Products extraction failed: %s", error)
        print("Products extraction failed. Check logs/extraction.log.")
        raise
if __name__ == "__main__":
    extract_products()
