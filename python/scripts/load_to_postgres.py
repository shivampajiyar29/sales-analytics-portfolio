"""
load_to_postgres.py
=====================================================================
Purpose
-------
A proper ETL pipeline that loads the cleaned Global Superstore data
into the normalized PostgreSQL schema (customers, products, regions,
orders) built in Step 4.

Pipeline stages (each logged explicitly):
  1. EXTRACT  -- read the cleaned CSV from Step 3
  2. TRANSFORM -- derive deduplicated dimension frames from the flat
                  cleaned data (customers, products, regions)
  3. LOAD     -- bulk-load all four tables using PostgreSQL's COPY
                 protocol, inside a SINGLE database transaction
  4. VALIDATE -- confirm every table's row count matches what we
                 expected to load, and that no order row failed to
                 resolve a foreign key, BEFORE committing anything

Design principles applied here (per project review):
------------------------------------------------------
- **Transactional integrity**: the entire load (customers -> products
  -> regions -> orders) happens inside ONE transaction. If validation
  fails at any point, we roll back everything -- the database is
  never left in a half-loaded state. This matters because orders
  depends on surrogate keys generated when products/regions are
  inserted; a partial failure there could otherwise corrupt
  referential integrity silently.
- **Bulk loading**: we use PostgreSQL's COPY protocol (via psycopg2's
  copy_expert) instead of row-by-row INSERTs or even
  pandas.DataFrame.to_sql()'s multi-row inserts. For 51,290+ rows,
  COPY is dramatically faster and is the standard professional
  approach for bulk-loading Postgres.
- **Idempotent re-runs**: the pipeline TRUNCATEs all four tables at
  the start of its transaction, so re-running this script produces
  the exact same end state every time rather than accumulating
  duplicate data on repeated runs.
- **Row-count validation as a hard gate**: nothing is committed until
  we've confirmed the database actually contains what we expect.

Schema classification (see docs/architecture/erd.md for full detail):
This is a HYBRID design -- a star-schema TOPOLOGY (one fact table,
three dimension tables, optimized for the aggregate-heavy analytical
queries this project runs) built from NORMALIZED dimension tables
(each dimension's non-key attributes depend only on its own primary
key, with no redundant repeated attribute groups) -- it is not a pure
3NF OLTP schema (which would model the country/region/market
hierarchy, customer/segment relationship, etc. as further separate
normalized tables), because that level of normalization would add
JOIN overhead with no analytical benefit for this project's query
patterns. This is a deliberate, common professional choice for
analytics databases and BI-facing schemas (e.g. Power BI's Kimball-
style modeling in Step 8 expects exactly this shape).

Usage
-----
    python python/scripts/load_to_postgres.py
"""

from __future__ import annotations

import io
import logging
import sys
from pathlib import Path

import pandas as pd
import sqlalchemy as sa

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))
from config.db_config import get_psycopg2_connection, get_sqlalchemy_engine, DB_SCHEMA  # noqa: E402

CLEANED_DATA_PATH = PROJECT_ROOT / "data" / "processed" / "orders_cleaned.csv"
LOG_PATH = PROJECT_ROOT / "logs" / "load_to_postgres.log"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler(LOG_PATH, mode="w", encoding="utf-8"),
    ],
)
logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# STAGE 1: EXTRACT
# ---------------------------------------------------------------------------
def extract_cleaned_orders(path: Path) -> pd.DataFrame:
    logger.info("STAGE 1/4: EXTRACT")
    if not path.exists():
        raise FileNotFoundError(
            f"{path} not found. Run clean_data.py (Step 3) first."
        )
    df = pd.read_csv(path, dtype={"postal_code": str}, parse_dates=["order_date", "ship_date"])
    logger.info(f"  Extracted {len(df):,} rows from {path.name}")
    return df


# ---------------------------------------------------------------------------
# STAGE 2: TRANSFORM -- build deduplicated dimension frames
# ---------------------------------------------------------------------------
def build_customers(df: pd.DataFrame) -> pd.DataFrame:
    customers = (
        df[["customer_id", "customer_name", "segment"]]
        .drop_duplicates(subset="customer_id")
        .reset_index(drop=True)
    )
    logger.info(f"  Built customers dimension: {len(customers):,} unique customers")
    return customers


def build_products(df: pd.DataFrame) -> pd.DataFrame:
    # Grain is (product_id, product_name) -- NOT product_id alone.
    # See docs/data_quality_report.md, Finding 9.
    products = (
        df[["product_id", "category", "sub_category", "product_name"]]
        .drop_duplicates(subset=["product_id", "product_name"])
        .reset_index(drop=True)
    )
    logger.info(f"  Built products dimension: {len(products):,} unique (product_id, product_name) pairs")
    return products


def build_regions(df: pd.DataFrame) -> pd.DataFrame:
    # Grain is the full observed (country, state, city, region, market)
    # combination -- see docs/data_quality_report.md, Finding 10.
    regions = (
        df[["country", "state", "city", "region", "market"]]
        .drop_duplicates()
        .reset_index(drop=True)
    )
    logger.info(f"  Built regions dimension: {len(regions):,} unique geography combinations")
    return regions


def transform(df: pd.DataFrame) -> dict[str, pd.DataFrame]:
    logger.info("STAGE 2/4: TRANSFORM")
    return {
        "customers": build_customers(df),
        "products": build_products(df),
        "regions": build_regions(df),
        "orders_raw": df,  # fact rows, before FK resolution
    }


# ---------------------------------------------------------------------------
# STAGE 3: LOAD -- bulk COPY inside a single transaction
# ---------------------------------------------------------------------------
def bulk_copy_dataframe(conn, table: str, df: pd.DataFrame, columns: list[str]) -> None:
    """
    Load a dataframe into a PostgreSQL table using the COPY protocol --
    the fastest bulk-loading method Postgres offers, and the standard
    approach for loading tens of thousands of rows or more (row-by-row
    INSERT or even multi-row INSERT batching is meaningfully slower at
    this scale).

    We stream the dataframe to an in-memory buffer using pandas'
    default CSV quoting (RFC 4180-style: fields containing the
    delimiter, quote character, or newlines are wrapped in double
    quotes, with embedded quotes doubled). Postgres's COPY command
    is told to use FORMAT csv (not FORMAT text) so it interprets that
    same quoting convention -- this matters in practice: a real
    product name in this dataset ('HP Designjet T520 ... 24" Color')
    contains a literal double-quote character. Using FORMAT text
    (which does NOT understand CSV-style quote-doubling) silently
    corrupted that value on first attempt at this pipeline -- it
    loaded, but as the WRONG string, which our foreign-key resolution
    validation step caught (148 products failed to round-trip
    correctly, cascading to 811 unresolved order rows). FORMAT csv
    fixes this at the source rather than trying to sanitize every
    special character by hand.

    NULL values are represented with the marker '\\N' so real nulls
    (e.g. postal_code) load correctly instead of becoming a literal
    empty string or the word "nan".
    """
    buffer = io.StringIO()
    df[columns].to_csv(buffer, sep="\t", header=False, index=False, na_rep="\\N")
    buffer.seek(0)

    with conn.cursor() as cur:
        cur.copy_expert(
            f"COPY {DB_SCHEMA}.{table} ({', '.join(columns)}) "
            f"FROM STDIN WITH (FORMAT csv, DELIMITER E'\\t', NULL '\\N')",
            buffer,
        )
    logger.info(f"  COPY'd {len(df):,} rows into {table}")


def resolve_foreign_keys(conn, orders_raw: pd.DataFrame) -> pd.DataFrame:
    """
    After products and regions are loaded (and their surrogate keys
    generated by SERIAL), read those keys back WITHIN THE SAME
    TRANSACTION (uncommitted data is visible to the transaction that
    wrote it) and merge them onto the fact rows, so orders can
    reference product_key/region_key instead of the raw natural-key
    columns.
    """
    with conn.cursor() as cur:
        cur.execute(f"SELECT product_key, product_id, product_name FROM {DB_SCHEMA}.products")
        rows = cur.fetchall()
        products_lookup = pd.DataFrame(rows, columns=["product_key", "product_id", "product_name"])

        cur.execute(
            f"SELECT region_key, country, state, city, region, market FROM {DB_SCHEMA}.regions"
        )
        rows = cur.fetchall()
        regions_lookup = pd.DataFrame(
            rows, columns=["region_key", "country", "state", "city", "region", "market"]
        )

    merged = orders_raw.merge(
        products_lookup, on=["product_id", "product_name"], how="left"
    ).merge(
        regions_lookup, on=["country", "state", "city", "region", "market"], how="left"
    )

    # Hard fail if any row didn't resolve a foreign key -- this would
    # mean our TRANSFORM stage's dimension-building logic doesn't
    # actually cover every row in the fact data, which must never
    # silently pass.
    unresolved_products = merged["product_key"].isna().sum()
    unresolved_regions = merged["region_key"].isna().sum()
    if unresolved_products > 0 or unresolved_regions > 0:
        raise ValueError(
            f"Foreign key resolution failed: {unresolved_products} rows "
            f"missing product_key, {unresolved_regions} rows missing "
            f"region_key. Aborting load -- transaction will be rolled back."
        )
    logger.info(f"  Resolved product_key and region_key for all {len(merged):,} order rows")
    return merged


def load(dims: dict[str, pd.DataFrame]) -> None:
    logger.info("STAGE 3/4: LOAD")
    conn = get_psycopg2_connection()
    try:
        with conn.cursor() as cur:
            # TRUNCATE ... RESTART IDENTITY makes this script safely
            # re-runnable: every run starts from a clean, known state
            # rather than accumulating duplicates. CASCADE handles the
            # FK dependency order automatically.
            cur.execute(
                f"TRUNCATE TABLE {DB_SCHEMA}.customers, {DB_SCHEMA}.products, "
                f"{DB_SCHEMA}.regions, {DB_SCHEMA}.orders RESTART IDENTITY CASCADE"
            )
        logger.info("  Truncated all 4 tables (idempotent re-run)")

        bulk_copy_dataframe(conn, "customers", dims["customers"],
                             ["customer_id", "customer_name", "segment"])
        bulk_copy_dataframe(conn, "products", dims["products"],
                             ["product_id", "category", "sub_category", "product_name"])
        bulk_copy_dataframe(conn, "regions", dims["regions"],
                             ["country", "state", "city", "region", "market"])

        orders_resolved = resolve_foreign_keys(conn, dims["orders_raw"])
        orders_resolved = orders_resolved.rename(columns={"row_id": "order_line_id"})
        order_columns = [
            "order_line_id", "order_id", "order_date", "ship_date", "ship_mode",
            "customer_id", "product_key", "region_key", "postal_code",
            "sales", "quantity", "discount", "profit", "shipping_cost", "order_priority",
        ]
        bulk_copy_dataframe(conn, "orders", orders_resolved, order_columns)

        validate_before_commit(conn, dims, orders_resolved)

        conn.commit()
        logger.info("  Transaction COMMITTED -- all 4 tables loaded successfully")
    except Exception:
        conn.rollback()
        logger.error("  Transaction ROLLED BACK -- no data was persisted")
        raise
    finally:
        conn.close()


# ---------------------------------------------------------------------------
# STAGE 4: VALIDATE -- hard gate before commit
# ---------------------------------------------------------------------------
def validate_before_commit(conn, dims: dict, orders_resolved: pd.DataFrame) -> None:
    """
    Confirm the database's row counts match what we expected to load,
    querying WITHIN the same open transaction (before commit). If
    anything doesn't match, we raise -- the caller's except block
    rolls back the entire transaction, so a bad load is never
    partially persisted.
    """
    logger.info("STAGE 4/4: VALIDATE (before commit)")
    expected_counts = {
        "customers": len(dims["customers"]),
        "products": len(dims["products"]),
        "regions": len(dims["regions"]),
        "orders": len(orders_resolved),
    }

    with conn.cursor() as cur:
        for table, expected in expected_counts.items():
            cur.execute(f"SELECT COUNT(*) FROM {DB_SCHEMA}.{table}")
            actual = cur.fetchone()[0]
            status = "PASS" if actual == expected else "FAIL"
            logger.info(f"  [{status}] {table}: expected {expected:,}, got {actual:,}")
            if actual != expected:
                raise ValueError(
                    f"Row count mismatch in {table}: expected {expected:,}, "
                    f"found {actual:,}. Aborting commit."
                )

    # Referential integrity spot-check: every FK in orders must resolve
    # to an existing row (COPY doesn't enforce constraints as strictly
    # mid-transaction in all configurations, so we double-check
    # explicitly rather than assuming the DDL constraints alone caught it).
    with conn.cursor() as cur:
        cur.execute(f"""
            SELECT COUNT(*) FROM {DB_SCHEMA}.orders o
            LEFT JOIN {DB_SCHEMA}.customers c ON o.customer_id = c.customer_id
            WHERE c.customer_id IS NULL
        """)
        orphaned_customers = cur.fetchone()[0]
        if orphaned_customers > 0:
            raise ValueError(f"{orphaned_customers} order rows reference a missing customer_id")
    logger.info("  [PASS] Referential integrity check: 0 orphaned customer_id references")


def main() -> None:
    df = extract_cleaned_orders(CLEANED_DATA_PATH)
    dims = transform(df)
    load(dims)
    logger.info("ETL pipeline completed successfully.")


if __name__ == "__main__":
    main()
