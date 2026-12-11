import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import create_engine, URL

# Locate and load the project's .env file
PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env")


def get_database_engine(database_type):
    """
    Create a SQLAlchemy connection engine
    for either the source or warehouse database.
    """

    if database_type not in ["SOURCE_DB", "WAREHOUSE_DB"]:
        raise ValueError("Invalid database type")

    host = os.getenv(f"{database_type}_HOST")
    port = os.getenv(f"{database_type}_PORT")
    name = os.getenv(f"{database_type}_NAME")
    user = os.getenv(f"{database_type}_USER")
    password = os.getenv(f"{database_type}_PASSWORD")

    # Check that all required credentials are available
    if not all([host, port, name, user, password]):
        raise ValueError(
            f"Missing credentials for {database_type}. "
            "Check your .env file."
        )

    # Build the PostgreSQL connection URL safely
    database_url = URL.create(
        drivername="postgresql+psycopg2",
        username=user,
        password=password,
        host=host,
        port=int(port),
        database=name
    )

    # Create and return the connection engine
    engine = create_engine(
        database_url,
        pool_pre_ping=True
    )

    return engine