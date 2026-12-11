
from source_connection import get_source_connection


def inspect_primary_keys():
    try:
        with get_source_connection() as connection:
            with connection.cursor() as cursor:

                cursor.execute("""
                    SELECT
                        tc.table_name,
                        kcu.column_name,
                        tc.constraint_name
                    FROM information_schema.table_constraints AS tc
                    JOIN information_schema.key_column_usage AS kcu
                        ON tc.constraint_name = kcu.constraint_name
                        AND tc.constraint_schema = kcu.constraint_schema
                    WHERE tc.constraint_type = 'PRIMARY KEY'
                      AND tc.table_schema = 'shop'
                    ORDER BY tc.table_name, kcu.ordinal_position;
                """)

                results = cursor.fetchall()

                if not results:
                    print("No primary key constraints found.")
                    return

                print("PRIMARY KEYS")
                print("=" * 50)

                for table, column, constraint in results:
                    print(f"{table}.{column} ({constraint})")

    except Exception as error:
        print("Primary key inspection failed!")
        print("Error:", error)


if __name__ == "__main__":
    inspect_primary_keys()
