import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import create_engine, text

load_dotenv(Path(__file__).with_name(".env"))

database_url = os.getenv("DATABASE_URL")

if not database_url or "YOUR_" in database_url:
    raise SystemExit("DATABASE_URL is missing or still contains placeholders.")

engine = create_engine(
    database_url,
    pool_pre_ping=True,
    connect_args={"connect_timeout": 15}
)

try:
    with engine.connect() as connection:
        result = connection.execute(
            text("SELECT current_database(), current_user")
        ).one()

        print("\nSUPABASE POSTGRESQL CONNECTED")
        print("Database:", result[0])
        print("Connected database user:", result[1])

        tables = connection.execute(text("""
            SELECT table_name
            FROM information_schema.tables
            WHERE table_schema = 'public'
              AND table_name IN ('shops', 'customers', 'transactions')
            ORDER BY table_name
        """)).scalars().all()

        print("\nVERIFIED TABLES:")
        for table in tables:
            print("  [OK]", table)

        views = connection.execute(text("""
            SELECT table_name
            FROM information_schema.views
            WHERE table_schema = 'public'
              AND table_name = 'customer_balances'
        """)).scalars().all()

        print("\nBALANCE VIEW:")
        print("  [OK] customer_balances" if views else "  [MISSING] customer_balances")

        if len(tables) != 3 or not views:
            raise SystemExit("Database connected, but the expected schema is incomplete.")

        print("\nDATABASE CONNECTION AND SCHEMA TEST PASSED!")

finally:
    engine.dispose()
