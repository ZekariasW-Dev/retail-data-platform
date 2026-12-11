
from database.source_connection import get_source_connection
from database.connection import get_connection


def extract_customers():
    try:
        # 1. Extract customers from Supabase
        with get_source_connection() as source_connection:
            with source_connection.cursor() as source_cursor:

                source_cursor.execute("""
                    SELECT
                        customer_id,
                        first_name,
                        last_name,
                        email,
                        phone,
                        signup_date,
                        is_active,
                        created_at,
                        updated_at
                    FROM shop.customers
                    ORDER BY customer_id;
                """)

                customers = source_cursor.fetchall()

        print(f"Extracted {len(customers)} customers from Supabase.")

        # 2. Load customers into the local warehouse
        with get_connection() as warehouse_connection:
            with warehouse_connection.cursor() as warehouse_cursor:

                # Create destination table
                warehouse_cursor.execute("""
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

                # Insert or update customers
                warehouse_cursor.executemany("""
                    INSERT INTO raw.customers (
                        customer_id,
                        first_name,
                        last_name,
                        email,
                        phone,
                        signup_date,
                        is_active,
                        created_at,
                        updated_at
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
                        updated_at = EXCLUDED.updated_at;
                """, customers)

        print("Customers successfully loaded into raw.customers.")

    except Exception as error:
        print("Customer extraction failed!")
        print("Error:", error)


if __name__ == "__main__":
    extract_customers()
