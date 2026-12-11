
from connection import get_connection


def test_database_connection():
    try:
        # Open a connection to PostgreSQL
        with get_connection() as connection:

            # Create a cursor to execute SQL
            with connection.cursor() as cursor:

                # Execute a SQL query
                cursor.execute("""
                    SELECT
                        current_database(),
                        current_user,
                        version();
                """)

                # Retrieve the query result
                result = cursor.fetchone()

                print("Database connection successful!")
                print("Database:", result[0])
                print("User:", result[1])
                print("PostgreSQL:", result[2])

    except Exception as error:
        print("Database connection failed!")
        print(error)


if __name__ == "__main__":
    test_database_connection()
