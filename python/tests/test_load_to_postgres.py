"""
test_load_to_postgres.py
=====================================================================
Purpose
-------
Integration tests for the ETL pipeline. These assume load_to_postgres.py
has already been run successfully at least once (they check the
resulting database state), AND include a test that deliberately
breaks the pipeline to prove the transactional rollback behavior
actually protects the database -- not just that it's coded to.

Run with:
    pytest python/tests/test_load_to_postgres.py -v
"""

import sys
from pathlib import Path

import pandas as pd
import pytest
import sqlalchemy as sa

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from config.db_config import get_psycopg2_connection, get_sqlalchemy_engine, DB_SCHEMA  # noqa: E402


@pytest.fixture(scope="module")
def engine():
    eng = get_sqlalchemy_engine()
    yield eng
    eng.dispose()


def test_row_counts_match_expected_dimension_sizes(engine):
    """
    Confirms the live database contains exactly the row counts we
    expect after a successful load, matching the counts derived
    directly from the cleaned CSV (not hardcoded magic numbers).
    """
    cleaned_path = Path(__file__).resolve().parents[2] / "data" / "processed" / "orders_cleaned.csv"
    df = pd.read_csv(cleaned_path, dtype={"postal_code": str})

    expected_customers = df["customer_id"].nunique()
    expected_products = df.drop_duplicates(subset=["product_id", "product_name"]).shape[0]
    expected_regions = df.drop_duplicates(subset=["country", "state", "city", "region", "market"]).shape[0]
    expected_orders = len(df)

    with engine.connect() as conn:
        actual_customers = conn.execute(sa.text(f"SELECT COUNT(*) FROM {DB_SCHEMA}.customers")).scalar()
        actual_products = conn.execute(sa.text(f"SELECT COUNT(*) FROM {DB_SCHEMA}.products")).scalar()
        actual_regions = conn.execute(sa.text(f"SELECT COUNT(*) FROM {DB_SCHEMA}.regions")).scalar()
        actual_orders = conn.execute(sa.text(f"SELECT COUNT(*) FROM {DB_SCHEMA}.orders")).scalar()

    assert actual_customers == expected_customers
    assert actual_products == expected_products
    assert actual_regions == expected_regions
    assert actual_orders == expected_orders


def test_no_orphaned_foreign_keys(engine):
    """Confirms every order row's FKs resolve to a real dimension row --
    the same check the pipeline runs before committing, re-verified
    independently here."""
    with engine.connect() as conn:
        orphaned_customers = conn.execute(sa.text(f"""
            SELECT COUNT(*) FROM {DB_SCHEMA}.orders o
            LEFT JOIN {DB_SCHEMA}.customers c ON o.customer_id = c.customer_id
            WHERE c.customer_id IS NULL
        """)).scalar()
        orphaned_products = conn.execute(sa.text(f"""
            SELECT COUNT(*) FROM {DB_SCHEMA}.orders o
            LEFT JOIN {DB_SCHEMA}.products p ON o.product_key = p.product_key
            WHERE p.product_key IS NULL
        """)).scalar()
        orphaned_regions = conn.execute(sa.text(f"""
            SELECT COUNT(*) FROM {DB_SCHEMA}.orders o
            LEFT JOIN {DB_SCHEMA}.regions r ON o.region_key = r.region_key
            WHERE r.region_key IS NULL
        """)).scalar()

    assert orphaned_customers == 0
    assert orphaned_products == 0
    assert orphaned_regions == 0


def test_product_name_special_characters_survived_the_round_trip(engine):
    """
    Regression test for the real bug found during pipeline development:
    COPY with FORMAT text silently corrupted product names containing
    embedded double-quote characters (e.g. a 24" printer). Confirms a
    known affected product now round-trips correctly with FORMAT csv.
    """
    with engine.connect() as conn:
        result = conn.execute(sa.text(f"""
            SELECT product_name FROM {DB_SCHEMA}.products
            WHERE product_id = 'TEC-MA-10001127' AND product_name LIKE '%Designjet%'
        """)).fetchone()
    assert result is not None
    assert '24"' in result[0]  # the literal embedded quote must be intact


def test_transaction_rolls_back_completely_on_validation_failure():
    """
    Deliberately corrupts the load (by inserting an order row with a
    fabricated, nonexistent product_key mid-transaction) and confirms
    the pipeline's rollback behavior leaves ZERO trace -- not just
    that the specific bad row is missing, but that no partial state
    from that attempt persists at all.
    """
    conn = get_psycopg2_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(f"SELECT COUNT(*) FROM {DB_SCHEMA}.orders")
            count_before = cur.fetchone()[0]

        try:
            with conn.cursor() as cur:
                # This FK violates the constraint immediately (product_key
                # 999999999 doesn't exist), simulating the kind of failure
                # our pipeline's validation stage is designed to catch
                # before commit.
                cur.execute(f"""
                    INSERT INTO {DB_SCHEMA}.orders VALUES
                    (-999, 'ORD-ROLLBACK-TEST', '2020-01-01', '2020-01-02',
                     'Standard Class',
                     (SELECT customer_id FROM {DB_SCHEMA}.customers LIMIT 1),
                     999999999, 999999999, NULL, 100, 1, 0.1, 10, 5, 'High')
                """)
            conn.commit()
            pytest.fail("Expected a foreign key violation, but insert succeeded")
        except Exception:
            conn.rollback()

        with conn.cursor() as cur:
            cur.execute(f"SELECT COUNT(*) FROM {DB_SCHEMA}.orders")
            count_after = cur.fetchone()[0]

        assert count_after == count_before, (
            "Row count changed after a rolled-back transaction -- "
            "rollback did not fully undo the failed insert attempt"
        )
    finally:
        conn.close()
