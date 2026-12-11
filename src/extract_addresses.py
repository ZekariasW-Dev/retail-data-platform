
from database.source_connection import get_source_connection
from database.connection import get_connection


def extract_addresses():
    try:
        # 1. Extract addresses from Supabase
        with get_source_connection() as source_connection:
            with source_connection.cursor() as source_cursor:

                source_cursor.execute("""
                    SELECT
                        address_id,
                        customer_id,
                        address_type,
                        address_line,
                        city,
                        state,
                        country,
                        postal_code,
                        is_default,
                        created_at,
                        updated_at
                    FROM shop.addresses
                    ORDER BY address_id;
                """)

                addresses = source_cursor.fetchall()

        print(f"Extracted {len(addresses)} addresses from Supabase.")

        # 2. Load addresses into the local warehouse
        with get_connection() as warehouse_connection:
            with warehouse_connection.cursor() as warehouse_cursor:

                # Create destination table
                warehouse_cursor.execute("""
                    CREATE TABLE IF NOT EXISTS raw.addresses (
                        address_id BIGINT PRIMARY KEY,
                        customer_id BIGINT NOT NULL,
                        address_type TEXT NOT NULL,
                        address_line TEXT NOT NULL,
                        city TEXT NOT NULL,
                        state TEXT NOT NULL,
                        country TEXT NOT NULL,
                        postal_code TEXT,
                        is_default BOOLEAN NOT NULL,
                        created_at TIMESTAMPTZ NOT NULL,
                        updated_at TIMESTAMPTZ NOT NULL
                    );
                """)

                # Insert or update addresses
                warehouse_cursor.executemany("""
                    INSERT INTO raw.addresses (
                        address_id,
                        customer_id,
                        address_type,
                        address_line,
                        city,
                        state,
                        country,
                        postal_code,
                        is_default,
                        created_at,
                        updated_at
                    )
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)

                    ON CONFLICT (address_id)
                    DO UPDATE SET
                        customer_id = EXCLUDED.customer_id,
                        address_type = EXCLUDED.address_type,
                        address_line = EXCLUDED.address_line,
                        city = EXCLUDED.city,
                        state = EXCLUDED.state,
                        country = EXCLUDED.country,
                        postal_code = EXCLUDED.postal_code,
                        is_default = EXCLUDED.is_default,
                        created_at = EXCLUDED.created_at,
                        updated_at = EXCLUDED.updated_at;
                """, addresses)

        print("Addresses successfully loaded into raw.addresses.")

    except Exception as error:
        print("Address extraction failed!")
        print("Error:", error)


if __name__ == "__main__":
    extract_addresses()
