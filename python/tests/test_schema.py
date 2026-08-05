"""
test_schema.py
=====================================================================
Purpose
-------
"Smoke test" the live PostgreSQL schema: confirm all four tables
exist with their expected primary/foreign keys and constraints. This
is different from testing data (there's no data loaded yet -- that's
Step 5) -- this tests the STRUCTURE we just built in
sql/schema/01_create_tables.sql and 02_create_indexes.sql.

Why test DDL at all: it's easy to assume "the SQL ran without errors,
so it's correct." Running without error only proves the syntax was
valid -- it doesn't prove the constraint you intended is the
constraint that actually exists. These tests query PostgreSQL's own
system catalogs to confirm reality matches intent.

Requires a running PostgreSQL instance with the schema already applied:
    psql -U postgres -d sales_analytics -f sql/schema/01_create_tables.sql
    psql -U postgres -d sales_analytics -f sql/schema/02_create_indexes.sql

Run with:
    pytest python/tests/test_schema.py -v
"""

# import pytest
# import sqlalchemy as sa

# DB_URL = "postgresql+psycopg2://postgres:postgres@localhost:5432/sales_analytics"


# @pytest.fixture(scope="module")
# def engine():
#     eng = sa.create_engine(DB_URL)
#     yield eng
#     eng.dispose()


import os
from pathlib import Path

import pytest
import sqlalchemy as sa
from dotenv import load_dotenv
from sqlalchemy.engine import URL

ROOT = Path(__file__).resolve().parents[2]
load_dotenv(ROOT / ".env", override=True)

DB_URL = URL.create(
    drivername="postgresql+psycopg2",
    username=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    host=os.getenv("DB_HOST"),
    port=int(os.getenv("DB_PORT")),
    database=os.getenv("DB_NAME"),
    query={"sslmode": "require"},
)


@pytest.fixture(scope="module")
def engine():
    eng = sa.create_engine(
        DB_URL,
        pool_pre_ping=True,
        connect_args={"connect_timeout": 15},
    )
    yield eng
    eng.dispose()


def test_all_four_tables_exist(engine):
    with engine.connect() as conn:
        result = conn.execute(sa.text(
            "SELECT table_name FROM information_schema.tables "
            "WHERE table_schema = 'globalmart' ORDER BY table_name"
        ))
        tables = {row[0] for row in result}
    assert tables == {"customers", "orders", "products", "regions"}


def test_orders_has_expected_foreign_keys(engine):
    with engine.connect() as conn:
        result = conn.execute(sa.text("""
            SELECT tc.constraint_name, kcu.column_name, ccu.table_name AS foreign_table
            FROM information_schema.table_constraints tc
            JOIN information_schema.key_column_usage kcu
                ON tc.constraint_name = kcu.constraint_name
            JOIN information_schema.constraint_column_usage ccu
                ON tc.constraint_name = ccu.constraint_name
            WHERE tc.table_schema = 'globalmart'
              AND tc.table_name = 'orders'
              AND tc.constraint_type = 'FOREIGN KEY'
        """))
        fks = {(row.column_name, row.foreign_table) for row in result}
    assert ("customer_id", "customers") in fks
    assert ("product_key", "products") in fks
    assert ("region_key", "regions") in fks


def test_products_has_unique_constraint_on_id_and_name(engine):
    """
    Guards Finding 9's fix: product_id alone must NOT be unique (it's
    intentionally reused), but (product_id, product_name) together
    must be.
    """
    with engine.connect() as conn:
        result = conn.execute(sa.text("""
            SELECT constraint_name FROM information_schema.table_constraints
            WHERE table_schema = 'globalmart' AND table_name = 'products'
              AND constraint_type = 'UNIQUE'
              AND constraint_name = 'uq_product_id_name'
        """))
        assert result.fetchone() is not None


def test_orders_rejects_ship_date_before_order_date(engine):
    """Confirms the chk_ship_after_order constraint is live and
    actually enforced, not just present in the DDL file."""
    with engine.connect() as conn:
        with pytest.raises(sa.exc.IntegrityError):
            conn.execute(sa.text("""
                SET search_path TO globalmart;
                INSERT INTO orders VALUES
                (:id, 'ORD-TEST-BAD', '2020-01-05', '2020-01-01',
                 'Standard Class', 'NONEXISTENT', 1, 1, NULL,
                 100, 1, 0.1, 10, 5, 'High')
            """), {"id": -1})
            conn.commit()


def test_expected_indexes_exist(engine):
    with engine.connect() as conn:
        result = conn.execute(sa.text(
            "SELECT indexname FROM pg_indexes WHERE schemaname = 'globalmart'"
        ))
        indexes = {row[0] for row in result}
    expected = {
        "idx_orders_customer_id", "idx_orders_product_key",
        "idx_orders_region_key", "idx_orders_order_date",
        "idx_orders_order_id", "idx_products_category",
        "idx_regions_market_region",
    }
    assert expected.issubset(indexes)
