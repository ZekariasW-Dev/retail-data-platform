
from source_connection import get_source_connection


TABLES = [
    "addresses",
    "categories",
    "customers",
    "order_items",
    "orders",
    "payments",
    "products",
]


def inspect_timestamps():
    try:
        with get_source_connection() as connection:
            with connection.cursor() as cursor:

                print("SOURCE TIMESTAMP INSPECTION")
                print("=" * 75)

                for table in TABLES:

                    query = f"""
                        SELECT
                            COUNT(*) AS total_records,
                            MIN(created_at) AS earliest_created,
                            MAX(created_at) AS latest_created,
                            MIN(updated_at) AS earliest_updated,
                            MAX(updated_at) AS latest_updated
                        FROM shop.{table};
                    """

                    cursor.execute(query)
                    result = cursor.fetchone()

                    total, min_created, max_created, min_updated, max_updated = result

                    print(f"\nTable: {table}")
                    print("-" * 55)
                    print(f"Total records:       {total}")
                    print(f"Earliest created:    {min_created}")
                    print(f"Latest created:      {max_created}")
                    print(f"Earliest updated:    {min_updated}")
                    print(f"Latest updated:      {max_updated}")

    except Exception as error:
        print("Timestamp inspection failed!")
        print("Error:", error)


if __name__ == "__main__":
    inspect_timestamps()
