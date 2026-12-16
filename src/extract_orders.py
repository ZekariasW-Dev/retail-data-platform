import os
import time
import logging
from datetime import datetime, timezone
from database.source_connection import get_source_connection
from database.connection import get_connection
BATCH_SIZE = 500
MAX_RETRIES = 3
PIPELINE_NAME = "extract_orders"
# Create logs directory
os.makedirs("logs", exist_ok=True)
logging.basicConfig(
    filename="logs/extraction.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)
def connect_with_retry(connection_function, database_name):
    """Try connecting up to three times."""
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            connection = connection_function()
            logging.info(
                "%s connection successful.",
                database_name
            )
            return connection
        except Exception as error:
            logging.warning(
                "%s connection attempt %s failed: %s",
                database_name,
                attempt,
                error
            )
            if attempt == MAX_RETRIES:
                raise
            time.sleep(2 ** attempt)
def extract_orders():
    start_time = datetime.now(timezone.utc)
    logging.info("Orders extraction started.")
    total_rows = 0
    try:
        # 1. Connect to the warehouse and prepare watermark table
        with connect_with_retry(
            get_connection, "Warehouse"
        ) as warehouse_connection:
            with warehouse_connection.cursor() as warehouse_cursor:
                warehouse_cursor.execute("""
                    CREATE SCHEMA IF NOT EXISTS raw;
                """)
                warehouse_cursor.execute("""
                    CREATE TABLE IF NOT EXISTS raw.etl_watermarks (
                        pipeline_name TEXT PRIMARY KEY,
                        last_successful_updated_at TIMESTAMPTZ
                    );
                """)
                warehouse_cursor.execute("""
                    CREATE TABLE IF NOT EXISTS raw.orders (
                        order_id BIGINT PRIMARY KEY,
                        customer_id BIGINT NOT NULL,
                        shipping_address_id BIGINT,
                        order_date TIMESTAMPTZ NOT NULL,
                        status TEXT NOT NULL,
                        total_amount NUMERIC NOT NULL,
                        created_at TIMESTAMPTZ NOT NULL,
                        updated_at TIMESTAMPTZ NOT NULL
                    );
                """)
                warehouse_cursor.execute("""
                    SELECT last_successful_updated_at
                    FROM raw.etl_watermarks
                    WHERE pipeline_name = %s;
                """, (PIPELINE_NAME,))
                watermark_row = warehouse_cursor.fetchone()
                last_watermark = (
                    watermark_row[0]
                    if watermark_row
                    else None
                )
                logging.info(
                    "Previous watermark: %s",
                    last_watermark
                )
                # 2. Connect to source and find extraction upper limit
                with connect_with_retry(
                    get_source_connection, "Source"
                ) as source_connection:
                    with source_connection.cursor() as source_cursor:
                        source_cursor.execute("""
                            SELECT MAX(updated_at)
                            FROM shop.orders;
                        """)
                        upper_watermark = source_cursor.fetchone()[0]
                        if upper_watermark is None:
                            logging.info("No source orders found.")
                            print("No source orders found.")
                            return
                        # 3. Read only new or changed records
                        query = """
                            SELECT
                                order_id,
                                customer_id,
                                shipping_address_id,
                                order_date,
                                status,
                                total_amount,
                                created_at,
                                updated_at
                            FROM shop.orders
                            WHERE updated_at <= %s
                        """
                        parameters = [upper_watermark]
                        if last_watermark is not None:
                            query += " AND updated_at >= %s"
                            parameters.append(last_watermark)
                        query += " ORDER BY updated_at, order_id"
                        with source_connection.cursor(
                            name="orders_stream"
                        ) as streaming_cursor:
                            streaming_cursor.execute(
                                query,
                                parameters
                            )
                            # 4. Process records in batches
                            while True:
                                orders = streaming_cursor.fetchmany(
                                    BATCH_SIZE
                                )
                                if not orders:
                                    break
                                with warehouse_connection.cursor() as load_cursor:
                                    load_cursor.executemany("""
                                        INSERT INTO raw.orders (
                                            order_id,
                                            customer_id,
                                            shipping_address_id,
                                            order_date,
                                            status,
                                            total_amount,
                                            created_at,
                                            updated_at
                                        )
                                        VALUES (
                                            %s, %s, %s, %s,
                                            %s, %s, %s, %s
                                        )
                                        ON CONFLICT (order_id)
                                        DO UPDATE SET
                                            customer_id = EXCLUDED.customer_id,
                                            shipping_address_id = EXCLUDED.shipping_address_id,
                                            order_date = EXCLUDED.order_date,
                                            status = EXCLUDED.status,
                                            total_amount = EXCLUDED.total_amount,
                                            created_at = EXCLUDED.created_at,
                                            updated_at = EXCLUDED.updated_at
                                        WHERE raw.orders.updated_at
                                            <= EXCLUDED.updated_at;
                                    """, orders)
                                total_rows += len(orders)
                                logging.info(
                                    "Loaded batch: %s rows.",
                                    len(orders)
                                )
                # 5. Save watermark only after successful extraction
                with warehouse_connection.cursor() as warehouse_cursor:
                    warehouse_cursor.execute("""
                        INSERT INTO raw.etl_watermarks (
                            pipeline_name,
                            last_successful_updated_at
                        )
                        VALUES (%s, %s)
                        ON CONFLICT (pipeline_name)
                        DO UPDATE SET
                            last_successful_updated_at = GREATEST(
                                raw.etl_watermarks.last_successful_updated_at,
                                EXCLUDED.last_successful_updated_at
                            );
                    """, (
                        PIPELINE_NAME,
                        upper_watermark
                    ))
        duration = (
            datetime.now(timezone.utc) - start_time
        ).total_seconds()
        logging.info(
            "Orders extraction completed. Rows: %s. Duration: %.2f seconds.",
            total_rows,
            duration
        )
        print("Orders extraction completed successfully.")
        print(f"Rows processed: {total_rows}")
        print(f"Watermark: {upper_watermark}")
        print(f"Duration: {duration:.2f} seconds")
    except Exception as error:
        logging.exception(
            "Orders extraction failed: %s",
            error
        )
        print("Orders extraction failed.")
        print("Check logs/extraction.log for details.")
        raise
if __name__ == "__main__":
    extract_orders()
