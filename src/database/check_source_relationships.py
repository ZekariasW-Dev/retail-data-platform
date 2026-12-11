
from source_connection import get_source_connection


RELATIONSHIPS = [
    ("addresses", "customer_id", "customers", "customer_id"),
    ("products", "category_id", "categories", "category_id"),
    ("orders", "customer_id", "customers", "customer_id"),
    ("orders", "shipping_address_id", "addresses", "address_id"),
    ("order_items", "order_id", "orders", "order_id"),
    ("order_items", "product_id", "products", "product_id"),
    ("payments", "order_id", "orders", "order_id"),
]


def check_source_relationships():
    try:
        with get_source_connection() as connection:
            with connection.cursor() as cursor:

                print("SOURCE RELATIONSHIP QUALITY CHECK")
                print("=" * 75)

                for child_table, child_column, parent_table, parent_column in RELATIONSHIPS:

                    query = f"""
                        SELECT
                            COUNT(*) FILTER (
                                WHERE child.{child_column} IS NULL
                            ) AS null_references,

                            COUNT(*) FILTER (
                                WHERE child.{child_column} IS NOT NULL
                                  AND parent.{parent_column} IS NULL
                            ) AS orphan_records

                        FROM shop.{child_table} AS child

                        LEFT JOIN shop.{parent_table} AS parent
                            ON child.{child_column} = parent.{parent_column};
                    """

                    cursor.execute(query)
                    nulls, orphans = cursor.fetchone()

                    print(
                        f"\n{child_table}.{child_column}"
                        f" -> {parent_table}.{parent_column}"
                    )
                    print(f"Null references: {nulls}")
                    print(f"Orphan records: {orphans}")

    except Exception as error:
        print("Relationship check failed!")
        print("Error:", error)


if __name__ == "__main__":
    check_source_relationships()
