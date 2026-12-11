
from database.source_connection import get_source_connection
from database.connection import get_connection


def extract_order_items():
    try:
        # 1. Extract order items from Supabase
        with get_source_connection() as source_connection:
            with source_connection.cursor() as source_cursor:

                source_cursor.execute("""
                    SELECT
                        order_item_id,
                        order_id,
                        product_id,
                        quantity,
                        unit_price,
                        discount_pct,
                        created_at,
                        updated_at
                    FROM shop.order_items
                    ORDER BY order_item_id;
                """)

                order_items = source_cursor.fetchall()

        print(
            f"Extracted {len(order_items)} order items from Supabase."
        )

        # 2. Load into the local warehouse
        with get_connection() as warehouse_connection:
            with warehouse_connection.cursor() as warehouse_cursor:

                # Create destination table
                warehouse_cursor.execute("""
                    CREATE TABLE IF NOT EXISTS raw.order_items (
                        order_item_id BIGINT PRIMARY KEY,
                        order_id BIGINT NOT NULL,
                        product_id BIGINT NOT NULL,
                        quantity INTEGER NOT NULL,
                        unit_price NUMERIC NOT NULL,
                        discount_pct NUMERIC NOT NULL,
                        created_at TIMESTAMPTZ NOT NULL,
                        updated_at TIMESTAMPTZ NOT NULL
                    );
                """)

                # Insert or update records
                warehouse_cursor.executemany("""
                    INSERT INTO raw.order_items (
                        order_item_id,
                        order_id,
                        product_id,
                        quantity,
                        unit_price,
                        discount_pct,
                        created_at,
                        updated_at
                    )
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)

                    ON CONFLICT (order_item_id)
                    DO UPDATE SET
                        order_id = EXCLUDED.order_id,
                        product_id = EXCLUDED.product_id,
                        quantity = EXCLUDED.quantity,
                        unit_price = EXCLUDED.unit_price,
                        discount_pct = EXCLUDED.discount_pct,
                        created_at = EXCLUDED.created_at,
                        updated_at = EXCLUDED.updated_at;
                """, order_items)

        print("Order items successfully loaded into raw.order_items.")

    except Exception as error:
        print("Order items extraction failed!")
        print("Error:", error)


if __name__ == "__main__":
    extract_order_items()
