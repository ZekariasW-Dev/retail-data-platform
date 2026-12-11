
from database.source_connection import get_source_connection
from database.connection import get_connection


def extract_products():
    try:
        # 1. Extract products from Supabase
        with get_source_connection() as source_connection:
            with source_connection.cursor() as source_cursor:

                source_cursor.execute("""
                    SELECT
                        product_id,
                        category_id,
                        sku,
                        product_name,
                        unit_price,
                        cost_price,
                        is_active,
                        created_at,
                        updated_at
                    FROM shop.products
                    ORDER BY product_id;
                """)

                products = source_cursor.fetchall()

        print(f"Extracted {len(products)} products from Supabase.")

        # 2. Load products into the local warehouse
        with get_connection() as warehouse_connection:
            with warehouse_connection.cursor() as warehouse_cursor:

                # Create destination table
                warehouse_cursor.execute("""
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

                # Insert or update products
                warehouse_cursor.executemany("""
                    INSERT INTO raw.products (
                        product_id,
                        category_id,
                        sku,
                        product_name,
                        unit_price,
                        cost_price,
                        is_active,
                        created_at,
                        updated_at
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
                        updated_at = EXCLUDED.updated_at;
                """, products)

        print("Products successfully loaded into raw.products.")

    except Exception as error:
        print("Product extraction failed!")
        print("Error:", error)


if __name__ == "__main__":
    extract_products()
