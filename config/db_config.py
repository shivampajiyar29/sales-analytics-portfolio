"""
db_config.py
=====================================================================
Purpose
-------
Single source of truth for database connection configuration. Reads
credentials from environment variables (via .env -- see .env.example)
rather than hardcoding them anywhere in the codebase.

Why two different connection objects are provided:
  - SQLAlchemy engine: used for ORM-style / pandas.read_sql operations
    (e.g. reading back generated surrogate keys) and for the SQL
    query layer in later steps.
  - Raw psycopg2 connection: required for PostgreSQL's COPY protocol,
    which is dramatically faster than row-by-row INSERTs for bulk
    loading and is NOT exposed through SQLAlchemy's standard API.
    Production ETL pipelines loading tens of thousands+ of rows
    almost always drop to COPY (or an equivalent bulk-load API) for
    this reason.
"""

from __future__ import annotations

import os
from pathlib import Path

import psycopg2
import sqlalchemy as sa
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / ".env")

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_NAME = os.getenv("DB_NAME", "sales_analytics")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD", "postgres")

# All of this project's objects live in a dedicated schema, not "public"
# -- see sql/schema/01_create_tables.sql.
DB_SCHEMA = "globalmart"


def get_sqlalchemy_engine() -> sa.Engine:
    """Return a SQLAlchemy engine for ORM/pandas-style operations."""
    url = (
        f"postgresql+psycopg2://{DB_USER}:{DB_PASSWORD}"
        f"@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    )
    return sa.create_engine(url)


def get_psycopg2_connection():
    """
    Return a raw psycopg2 connection for COPY-based bulk loading.

    Note: autocommit is explicitly OFF. The caller is responsible for
    committing or rolling back -- this is deliberate, since our ETL
    pipeline needs one transaction to span multiple table loads (see
    load_to_postgres.py), not one transaction per statement.
    """
    conn = psycopg2.connect(
        host=DB_HOST, port=DB_PORT, dbname=DB_NAME,
        user=DB_USER, password=DB_PASSWORD,
    )
    conn.autocommit = False
    return conn
