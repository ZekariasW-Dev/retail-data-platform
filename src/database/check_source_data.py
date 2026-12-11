
from source_connection import get_source_connection


TABLES = {
    "addresses": "address_id",
    "categories": "category_id",
    "customers": "customer_id",
    "order_items": "order_item_id",
    "orders": "order_id",
    "payments": "payment_id",
    "products": "product_id",
}


def check_source_data():
    try:
        with get_source_connection() as connection:
            with connection.cursor() as cursor:

                print("SOURCE DATA QUALITY CHECK")
                print("=" * 65)

                for table, column in TABLES.items():

                    query = f"""
                        SELECT
                            COUNT(*) AS total_rows,
                            COUNT({column}) AS non_null_ids,
                            COUNT(DISTINCT {column}) AS unique_ids
                        FROM shop.{table};
                    """

                    cursor.execute(query)
                    total, non_null, unique = cursor.fetchone()

                    duplicates = non_null - unique
                    null_ids = total - non_null

                    print(f"\nTable: {table}")
                    print(f"Total rows: {total}")
                    print(f"Unique IDs: {unique}")
                    print(f"Duplicate IDs: {duplicates}")
                    print(f"Null IDs: {null_ids}")

    except Exception as error:
        print("Data quality check failed!")
        print("Error:", error)


if __name__ == "__main__":
    check_source_data()
