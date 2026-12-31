
from sqlalchemy import text

from app.database.session import engine

def test_connection():

    try:

        with engine.connect() as connection:

            result = connection.execute(
                text("""
                    SELECT
                        current_database(),
                        current_user,
                        version()
                """)
            )

            database, user, version = result.fetchone()

            print("Database connection successful!")
            print("Database:", database)
            print("User:", user)
            print("PostgreSQL:", version.split(",")[0])

    except Exception as e:

        print("Database connection failed!")
        print("Error:", e)

        raise

    finally:
        engine.dispose()

if __name__ == "__main__":
    test_connection()