
from source_connection import get_source_connection


def inspect_source_values():
    try:
        with get_source_connection() as connection:
            with connection.cursor() as cursor:

                # 1. Order statuses
                print("\n1. ORDER STATUSES")
                print("-" * 50)

                cursor.execute("""
                    SELECT status, COUNT(*)
                    FROM shop.orders
                    GROUP BY status
                    ORDER BY COUNT(*) DESC;
                """)

                for status, count in cursor.fetchall():
                    print(f"{status}: {count}")

                # 2. Payment methods
                print("\n2. PAYMENT METHODS")
                print("-" * 50)

                cursor.execute("""
                    SELECT payment_method, COUNT(*)
                    FROM shop.payments
                    GROUP BY payment_method
                    ORDER BY COUNT(*) DESC;
                """)

                for method, count in cursor.fetchall():
                    print(f"{method}: {count}")

                # 3. Payment statuses
                print("\n3. PAYMENT STATUSES")
                print("-" * 50)

                cursor.execute("""
                    SELECT payment_status, COUNT(*)
                    FROM shop.payments
                    GROUP BY payment_status
                    ORDER BY COUNT(*) DESC;
                """)

                for status, count in cursor.fetchall():
                    print(f"{status}: {count}")

                # 4. Product categories
                print("\n4. PRODUCT CATEGORIES")
                print("-" * 50)

                cursor.execute("""
                    SELECT
                        c.category_name,
                        COUNT(p.product_id)
                    FROM shop.categories AS c
                    LEFT JOIN shop.products AS p
                        ON c.category_id = p.category_id
                    GROUP BY c.category_id, c.category_name
                    ORDER BY c.category_name;
                """)

                for category, count in cursor.fetchall():
                    print(f"{category}: {count} products")

                # 5. Order date range
                print("\n5. ORDER DATE RANGE")
                print("-" * 50)

                cursor.execute("""
                    SELECT
                        MIN(order_date),
                        MAX(order_date),
                        COUNT(*)
                    FROM shop.orders;
                """)

                earliest, latest, total = cursor.fetchone()

                print("Earliest order:", earliest)
                print("Latest order:", latest)
                print("Total orders:", total)

    except Exception as error:
        print("Source value inspection failed!")
        print("Error:", error)


if __name__ == "__main__":
    inspect_source_values()
