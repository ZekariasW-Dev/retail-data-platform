
import os
import psycopg
from dotenv import load_dotenv

# Load configuration from the .env file
load_dotenv()

def get_connection():
    """Create and return a PostgreSQL connection."""

    return psycopg.connect(
        host=os.getenv("WAREHOUSE_HOST"),
        port=os.getenv("WAREHOUSE_PORT"),
        dbname=os.getenv("WAREHOUSE_DB"),
        user=os.getenv("WAREHOUSE_USER"),
        password=os.getenv("WAREHOUSE_PASSWORD")
    )
