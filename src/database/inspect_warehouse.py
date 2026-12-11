
from connection import get_connection


def inspect_warehouse():

    with get_connection() as connection:
        with connection.cursor() as cursor:

            cursor.execute("""
                SELECT schema_name
                FROM information_schema.schemata
                ORDER BY schema_name;
            """)

            schemas = cursor.fetchall()

            print("Schemas in retail_warehouse:")

            for schema in schemas:
                print("-", schema[0])


if __name__ == "__main__":
    inspect_warehouse()
