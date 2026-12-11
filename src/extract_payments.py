
from database.source_connection import get_source_connection
from database.connection import get_connection


def extract_payments():
    try:
        # 1. Extract payments from Supabase
        with get_source_connection() as source_connection:
            with source_connection.cursor() as source_cursor:
                source_cursor.execute("""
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
                    ORDER BY payment_id;
                """)

                payments = source_cursor.fetchall()

        print(f"Extracted {len(payments)} payments from Supabase.")

        # 2. Load payments into our local warehouse
        with get_connection() as warehouse_connection:
            with warehouse_connection.cursor() as warehouse_cursor:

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

                warehouse_cursor.executemany("""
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
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)

                    ON CONFLICT (payment_id)
                    DO UPDATE SET
                        order_id = EXCLUDED.order_id,
                        payment_method = EXCLUDED.payment_method,
                        payment_status = EXCLUDED.payment_status,
                        amount = EXCLUDED.amount,
                        transaction_ref = EXCLUDED.transaction_ref,
                        paid_at = EXCLUDED.paid_at,
                        created_at = EXCLUDED.created_at,
                        updated_at = EXCLUDED.updated_at;
                """, payments)

        print("Payments successfully loaded into raw.payments.")

    except Exception as error:
        print("Payments extraction failed!")
        print("Error:", error)


if __name__ == "__main__":
    extract_payments()
