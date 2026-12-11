
from source_connection import get_source_connection


def test_source_connection():
    try:
        with get_source_connection() as connection:
            with connection.cursor() as cursor:

                cursor.execute("""
                    SELECT
                        current_database(),
                        current_user,
                        version();
                """)

                result = cursor.fetchone()

                print("Supabase connection successful!")
                print("Database:", result[0])
                print("User:", result[1])
                print("PostgreSQL:", result[2])

    except Exception as error:
        print("Supabase connection failed!")
        print("Error:", error)


if __name__ == "__main__":
    test_source_connection()
