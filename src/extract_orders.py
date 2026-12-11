
from database.source_connection import get_source_connection
from database.connection import get_connection


def extract_orders():
    try:
        # 1. Extract orders from Supabase
        with get_source_connection() as source_connection:
            with source_connection.cursor() as source_cursor:

                source_cursor.execute("""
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
                    ORDER BY order_id;
                """)

                orders = source_cursor.fetchall()

        print(f"Extracted {len(orders)} orders from Supabase.")

        # 2. Load orders into the local warehouse
        with get_connection() as warehouse_connection:
            with warehouse_connection.cursor() as warehouse_cursor:

                # Create destination table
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

                # Insert or update orders
                warehouse_cursor.executemany("""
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
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)

                    ON CONFLICT (order_id)
                    DO UPDATE SET
                        customer_id = EXCLUDED.customer_id,
                        shipping_address_id = EXCLUDED.shipping_address_id,
                        order_date = EXCLUDED.order_date,
                        status = EXCLUDED.status,
                        total_amount = EXCLUDED.total_amount,
                        created_at = EXCLUDED.created_at,
                        updated_at = EXCLUDED.updated_at;
                """, orders)

        print("Orders successfully loaded into raw.orders.")

    except Exception as error:
        print("Order extraction failed!")
        print("Error:", error)


if __name__ == "__main__":
    extract_orders()
