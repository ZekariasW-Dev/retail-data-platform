
from source_connection import get_source_connection


def inspect_source():
    try:
        with get_source_connection() as connection:
            with connection.cursor() as cursor:

                # Check whether the shop schema exists
                cursor.execute("""
                    SELECT schema_name
                    FROM information_schema.schemata
                    WHERE schema_name = 'shop';
                """)

                schema = cursor.fetchone()

                if schema is None:
                    print("The shop schema was not found.")
                    return

                print("Schema found:", schema[0])

                # Retrieve all tables and their columns
                cursor.execute("""
                    SELECT
                        table_name,
                        column_name,
                        data_type,
                        is_nullable
                    FROM information_schema.columns
                    WHERE table_schema = 'shop'
                    ORDER BY table_name, ordinal_position;
                """)

                columns = cursor.fetchall()

                current_table = None

                for table_name, column_name, data_type, nullable in columns:

                    if table_name != current_table:
                        current_table = table_name
                        print(f"\nTable: {current_table}")
                        print("-" * 50)

                    print(
                        f"  {column_name:<25} "
                        f"{data_type:<20} "
                        f"Nullable: {nullable}"
                    )

    except Exception as error:
        print("Source inspection failed!")
        print("Error:", error)


if __name__ == "__main__":
    inspect_source()
