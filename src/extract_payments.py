import os
import time
import logging
from datetime import datetime, timezone
from database.source_connection import get_source_connection
from database.connection import get_connection
BATCH_SIZE = 500
MAX_RETRIES = 3
PIPELINE_NAME = "extract_payments"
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
def extract_payments():
    start_time = datetime.now(timezone.utc)
    total_rows = 0
    logging.info("Payments extraction started.")
    try:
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
                    CREATE TABLE IF NOT EXISTS raw.payments (
                        payment_id BIGINT PRIMARY KEY,
                        order_id BIGINT NOT NULL,
                        payment_method TEXT NOT NULL,
                        payment_status TEXT NOT NULL,
                        amount NUMERIC NOT NULL,
                        transaction_ref TEXT,
                        paid_at TIMESTAMPTZ,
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
                last_watermark = watermark_row[0] if watermark_row else None
                logging.info("Previous watermark: %s", last_watermark)
            with connect_with_retry(
                get_source_connection, "Source"
            ) as source_connection:
                with source_connection.cursor() as source_cursor:
                    source_cursor.execute("""
                        SELECT MAX(updated_at)
                        FROM shop.payments;
                    """)
                    upper_watermark = source_cursor.fetchone()[0]
                if upper_watermark is None:
                    logging.info("No source payments found.")
                    print("No source payments found.")
                    return
                query = """
                    SELECT
                        payment_id,
                        order_id,
                        payment_method,
                        payment_status,
                        amount,
                        transaction_ref,
                        paid_at,
                        created_at,
                        updated_at
                    FROM shop.payments
                    WHERE updated_at <= %s
                """
                parameters = [upper_watermark]
                if last_watermark is not None:
                    query += " AND updated_at >= %s"
                    parameters.append(last_watermark)
                query += " ORDER BY updated_at, payment_id"
                with source_connection.cursor(
                    name="payments_stream"
                ) as streaming_cursor:
                    streaming_cursor.execute(query, parameters)
                    while True:
                        payments = streaming_cursor.fetchmany(BATCH_SIZE)
                        if not payments:
                            break
                        with warehouse_connection.cursor() as load_cursor:
                            load_cursor.executemany("""
                                INSERT INTO raw.payments (
                                    payment_id,
                                    order_id,
                                    payment_method,
                                    payment_status,
                                    amount,
                                    transaction_ref,
                                    paid_at,
                                    created_at,
                                    updated_at
                                )
                                VALUES (
                                    %s, %s, %s, %s, %s,
                                    %s, %s, %s, %s
                                )
                                ON CONFLICT (payment_id)
                                DO UPDATE SET
                                    order_id = EXCLUDED.order_id,
                                    payment_method = EXCLUDED.payment_method,
                                    payment_status = EXCLUDED.payment_status,
                                    amount = EXCLUDED.amount,
                                    transaction_ref = EXCLUDED.transaction_ref,
                                    paid_at = EXCLUDED.paid_at,
                                    created_at = EXCLUDED.created_at,
                                    updated_at = EXCLUDED.updated_at
                                WHERE raw.payments.updated_at
                                    <= EXCLUDED.updated_at;
                            """, payments)
                        total_rows += len(payments)
                        logging.info(
                            "Loaded payments batch: %s rows.",
                            len(payments)
                        )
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
                """, (PIPELINE_NAME, upper_watermark))
        duration = (
            datetime.now(timezone.utc) - start_time
        ).total_seconds()
        logging.info(
            "Payments extraction completed. Rows: %s. Duration: %.2f seconds.",
            total_rows, duration
        )
        print("Payments extraction completed successfully.")
        print(f"Rows processed: {total_rows}")
        print(f"Watermark: {upper_watermark}")
        print(f"Duration: {duration:.2f} seconds")
    except Exception as error:
        logging.exception("Payments extraction failed: %s", error)
        print("Payments extraction failed.")
        print("Check logs/extraction.log for details.")
        raise
if __name__ == "__main__":
    extract_payments()
