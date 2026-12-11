
from database.source_connection import get_source_connection
from database.connection import get_connection


def extract_categories():
    try:
        # 1. Read categories from Supabase
        with get_source_connection() as source_connection:
            with source_connection.cursor() as source_cursor:

                source_cursor.execute("""
                    SELECT
                        category_id,
                        category_name,
                        description,
                        created_at,
                        updated_at
                    FROM shop.categories
                    ORDER BY category_id;
                """)

                categories = source_cursor.fetchall()

        print(f"Extracted {len(categories)} categories from Supabase.")

        # 2. Connect to the local warehouse
        with get_connection() as warehouse_connection:
            with warehouse_connection.cursor() as warehouse_cursor:

                # 3. Create the destination table if necessary
                warehouse_cursor.execute("""
                    CREATE TABLE IF NOT EXISTS raw.categories (
                        category_id INTEGER PRIMARY KEY,
                        category_name TEXT NOT NULL,
                        description TEXT,
                        created_at TIMESTAMPTZ NOT NULL,
                        updated_at TIMESTAMPTZ NOT NULL
                    );
                """)

                # 4. Insert or update the extracted records
                warehouse_cursor.executemany("""
                    INSERT INTO raw.categories (
                        category_id,
                        category_name,
                        description,
                        created_at,
                        updated_at
                    )
                    VALUES (%s, %s, %s, %s, %s)

                    ON CONFLICT (category_id)
                    DO UPDATE SET
                        category_name = EXCLUDED.category_name,
                        description = EXCLUDED.description,
                        created_at = EXCLUDED.created_at,
                        updated_at = EXCLUDED.updated_at;
                """, categories)

        print("Categories successfully loaded into raw.categories.")

    except Exception as error:
        print("Category extraction failed!")
        print("Error:", error)


if __name__ == "__main__":
    extract_categories()
