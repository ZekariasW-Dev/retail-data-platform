
import os
import psycopg
from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()


def get_source_connection():
    """Connect to the Supabase source database."""

    return psycopg.connect(
        host=os.getenv("SOURCE_HOST"),
        port=int(os.getenv("SOURCE_PORT", "5432")),
        dbname=os.getenv("SOURCE_DB"),
        user=os.getenv("SOURCE_USER"),
        password=os.getenv("SOURCE_PASSWORD"),
        sslmode="require"
    )
