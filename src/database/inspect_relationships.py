
from source_connection import get_source_connection


def inspect_relationships():
    try:
        with get_source_connection() as connection:
            with connection.cursor() as cursor:

                cursor.execute("""
                    SELECT
                        tc.table_name AS source_table,
                        kcu.column_name AS source_column,
                        ccu.table_name AS referenced_table,
                        ccu.column_name AS referenced_column,
                        tc.constraint_name
                    FROM information_schema.table_constraints AS tc
                    JOIN information_schema.key_column_usage AS kcu
                        ON tc.constraint_name = kcu.constraint_name
                        AND tc.constraint_schema = kcu.constraint_schema
                    JOIN information_schema.constraint_column_usage AS ccu
                        ON ccu.constraint_name = tc.constraint_name
                        AND ccu.constraint_schema = tc.constraint_schema
                    WHERE tc.constraint_type = 'FOREIGN KEY'
                        AND tc.table_schema = 'shop'
                    ORDER BY tc.table_name, kcu.column_name;
                """)

                relationships = cursor.fetchall()

                if not relationships:
                    print("No foreign key constraints found.")
                    return

                print("FOREIGN KEY RELATIONSHIPS")
                print("=" * 75)

                for row in relationships:
                    source_table, source_column, referenced_table, referenced_column, constraint = row

                    print(
                        f"{source_table}.{source_column}"
                        f" --> "
                        f"{referenced_table}.{referenced_column}"
                    )

    except Exception as error:
        print("Relationship inspection failed!")
        print("Error:", error)


if __name__ == "__main__":
    inspect_relationships()
