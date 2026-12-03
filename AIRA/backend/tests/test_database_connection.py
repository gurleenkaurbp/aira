
from sqlalchemy import text

from app.db.database import engine


def test_postgresql_connection():
    """
    Verify that AIRA can connect to PostgreSQL
    and execute a basic SQL query.
    """

    with engine.connect() as connection:

        result = connection.execute(
            text("SELECT 1")
        )

        value = result.scalar_one()

        assert value == 1


def test_database_name():
    """
    Verify that the connection points to aira_db.
    """

    with engine.connect() as connection:

        result = connection.execute(
            text("SELECT current_database()")
        )

        database_name = result.scalar_one()

        assert database_name == "aira_db"
