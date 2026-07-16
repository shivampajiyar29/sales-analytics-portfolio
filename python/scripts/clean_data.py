"""
clean_data.py
=====================================================================
Purpose
-------
Transform the raw Global Superstore CSV into a clean, validated,
analysis-ready dataset. Every transformation below is directly
justified by a finding in docs/data_quality_report.md -- this script
should be read side-by-side with that document.

Design principles
------------------
1. Non-destructive: reads from data/raw/ (never modified), writes to
   data/processed/. You can always re-run this from scratch.
2. Explicit over implicit: every transformation has a comment
   explaining WHY, referencing the specific data quality finding.
3. Validated output: the cleaned dataframe is checked against a
   Pandera schema before being saved. If the data doesn't match our
   documented expectations, the script fails loudly instead of
   silently saving bad data.
4. No fabrication: this script cleans and standardizes REAL data. It
   does not invent, impute, or guess values that aren't there. This
   project does not include a Returns table -- the source dataset has
   no real, reliably-joinable Returns data (see
   docs/data_quality_report.md, Finding 8), and we chose not to
   fabricate one. The schema and analysis are scoped to Orders,
   Customers, Products, and Regions only.

Usage
-----
    python python/scripts/clean_data.py
"""

from __future__ import annotations

import logging
import sys
from pathlib import Path

import pandas as pd
import pandera.pandas as pa
from pandera import Column, Check

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_DATA_PATH = PROJECT_ROOT / "data" / "raw" / "global_superstore_orders_raw.csv"
PROCESSED_DATA_PATH = PROJECT_ROOT / "data" / "processed" / "orders_cleaned.csv"
LOG_PATH = PROJECT_ROOT / "logs" / "clean_data.log"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler(LOG_PATH, mode="w", encoding="utf-8"),
    ],
)
logger = logging.getLogger(__name__)

# Maps raw CSV column names -> clean snake_case names.
# Why snake_case: PostgreSQL treats unquoted identifiers as lowercase,
# and mixed-case/spaced column names ("Sub-Category") force everyone
# downstream (SQL, Power BI, Python) to use quoting/bracket syntax
# forever. Standardizing once, here, avoids that pain everywhere else.
COLUMN_RENAME_MAP = {
    "Row ID": "row_id",
    "Order ID": "order_id",
    "Order Date": "order_date",
    "Ship Date": "ship_date",
    "Ship Mode": "ship_mode",
    "Customer ID": "customer_id",
    "Customer Name": "customer_name",
    "Segment": "segment",
    "City": "city",
    "State": "state",
    "Country": "country",
    "Postal Code": "postal_code",
    "Market": "market",
    "Region": "region",
    "Product ID": "product_id",
    "Category": "category",
    "Sub-Category": "sub_category",
    "Product Name": "product_name",
    "Sales": "sales",
    "Quantity": "quantity",
    "Discount": "discount",
    "Profit": "profit",
    "Shipping Cost": "shipping_cost",
    "Order Priority": "order_priority",
}


def load_raw_data(path: Path) -> pd.DataFrame:
    """Load the raw CSV. Same encoding as profiling -- source file uses
    extended-ASCII (latin1), not UTF-8."""
    df = pd.read_csv(path, encoding="latin1")
    logger.info(f"Loaded raw data: {df.shape[0]:,} rows, {df.shape[1]} columns")
    return df


def standardize_column_names(df: pd.DataFrame) -> pd.DataFrame:
    """Rename columns to snake_case per COLUMN_RENAME_MAP."""
    df = df.rename(columns=COLUMN_RENAME_MAP)
    logger.info("Standardized column names to snake_case")
    return df


def parse_date_columns(df: pd.DataFrame) -> pd.DataFrame:
    """
    Parse order_date and ship_date as real datetime objects.

    Finding 2 (data_quality_report.md): raw dates are DD-MM-YYYY
    (hyphen-separated, day first) -- NOT the commonly assumed
    MM/DD/YYYY. Using the wrong format here would silently produce
    NaT for every row, breaking every downstream time-based KPI.
    """
    df["order_date"] = pd.to_datetime(df["order_date"], format="%d-%m-%Y")
    df["ship_date"] = pd.to_datetime(df["ship_date"], format="%d-%m-%Y")
    logger.info(
        f"Parsed dates. order_date range: "
        f"{df['order_date'].min().date()} to {df['order_date'].max().date()}"
    )
    return df


def clean_postal_code(df: pd.DataFrame) -> pd.DataFrame:
    """
    Convert postal_code from float64 (e.g. 10024.0) to a clean,
    zero-padded 5-digit string for US rows, and leave it null
    everywhere else.

    Finding 1 (data_quality_report.md): postal_code is 80.51% missing
    -- this is EXPECTED (most countries in this dataset don't have a
    postal code recorded), not a data error. We do NOT impute a
    value. We only fix the REPRESENTATION of values that do exist:
    pandas loaded them as float64, which drops leading zeros (e.g. a
    Massachusetts zip "02108" becomes 2108.0). We restore the correct
    5-digit string form without inventing any new data.
    """
    def format_zip(val):
        if pd.isna(val):
            return pd.NA
        return str(int(val)).zfill(5)

    df["postal_code"] = df["postal_code"].apply(format_zip)
    n_null = df["postal_code"].isna().sum()
    logger.info(
        f"Cleaned postal_code representation. "
        f"{n_null:,} nulls preserved as-is (not imputed)."
    )
    return df


def strip_whitespace_from_text_columns(df: pd.DataFrame) -> pd.DataFrame:
    """
    Trim leading/trailing whitespace from all text (object) columns.

    Why: whitespace differences ("Consumer " vs "Consumer") are
    invisible in a spreadsheet but create phantom duplicate categories
    in SQL GROUP BY and Power BI slicers. This wasn't flagged in
    profiling as a major issue, but it's a cheap, safe, standard
    defensive step -- and cheap defensive steps are worth doing even
    when profiling shows a clean signal, since a future data refresh
    might not be as clean.
    """
    text_columns = df.select_dtypes(include=["object", "str"]).columns
    for col in text_columns:
        df[col] = df[col].astype(str).str.strip()
    logger.info(f"Stripped whitespace from {len(text_columns)} text columns")
    return df


def validate_no_duplicate_row_ids(df: pd.DataFrame) -> None:
    """
    Assert row_id uniqueness. Finding 3 confirmed 0 duplicates in the
    raw file, but we check again here defensively: if a future data
    refresh introduces duplicates, we want the pipeline to fail loudly
    rather than silently load corrupted data.
    """
    n_dupes = df["row_id"].duplicated().sum()
    if n_dupes > 0:
        raise ValueError(
            f"Found {n_dupes} duplicate row_id values. "
            "Aborting -- row_id must be unique (order line-item grain)."
        )
    logger.info("Validated: row_id is unique across all rows")


def build_validation_schema() -> pa.DataFrameSchema:
    """
    Define the Pandera schema that encodes every data quality
    assumption from data_quality_report.md as an executable check.

    Why a schema (not just print statements): a schema is a single
    source of truth for "what does valid data look like" that fails
    the pipeline explicitly if violated -- this is the same pattern
    used in production data pipelines (dbt tests, Great Expectations,
    Pandera) to prevent bad data from silently reaching a database or
    dashboard.
    """
    return pa.DataFrameSchema(
        {
            "row_id": Column(int, unique=True, nullable=False),
            "order_id": Column(str, nullable=False),
            "order_date": Column(pd.Timestamp, nullable=False),
            "ship_date": Column(pd.Timestamp, nullable=False),
            "ship_mode": Column(str, nullable=False),
            "customer_id": Column(str, nullable=False),
            "customer_name": Column(str, nullable=False),
            "segment": Column(
                str, Check.isin(["Consumer", "Corporate", "Home Office"])
            ),
            "city": Column(str, nullable=False),
            "state": Column(str, nullable=False),
            "country": Column(str, nullable=False),
            "postal_code": Column(str, nullable=True),  # 80% expected null
            "market": Column(str, nullable=False),
            "region": Column(str, nullable=False),
            "product_id": Column(str, nullable=False),
            "category": Column(
                str, Check.isin(["Furniture", "Office Supplies", "Technology"])
            ),
            "sub_category": Column(str, nullable=False),
            "product_name": Column(str, nullable=False),
            "sales": Column(float, Check.greater_than(0), nullable=False),
            "quantity": Column(int, Check.greater_than(0), nullable=False),
            "discount": Column(
                float, Check.in_range(0, 1), nullable=False
            ),
            "profit": Column(float, nullable=False),  # can legitimately be negative
            "shipping_cost": Column(
                float, Check.greater_than_or_equal_to(0), nullable=False
            ),
            "order_priority": Column(
                str, Check.isin(["Critical", "High", "Medium", "Low"])
            ),
        },
        # Ship date must never precede order date (Finding 4 confirmed
        # 0 violations in raw data -- kept here as an ongoing guarantee).
        checks=Check(
            lambda df: (df["ship_date"] >= df["order_date"]).all(),
            error="ship_date must be on or after order_date",
        ),
        strict=False,  # allow columns beyond the schema without failing
        coerce=False,
    )


def validate_cleaned_data(df: pd.DataFrame) -> pd.DataFrame:
    """Run the Pandera schema against the cleaned dataframe. Raises a
    detailed SchemaError if any row violates any check."""
    schema = build_validation_schema()
    validated_df = schema.validate(df, lazy=True)  # lazy=True collects ALL errors
    logger.info(f"Schema validation PASSED for all {len(validated_df):,} rows")
    return validated_df


def main() -> None:
    df = load_raw_data(RAW_DATA_PATH)
    df = standardize_column_names(df)
    df = parse_date_columns(df)
    df = clean_postal_code(df)
    df = strip_whitespace_from_text_columns(df)
    validate_no_duplicate_row_ids(df)

    try:
        df = validate_cleaned_data(df)
    except pa.errors.SchemaErrors as exc:
        logger.error("Schema validation FAILED. See details below:")
        logger.error(exc.failure_cases)
        raise

    PROCESSED_DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(PROCESSED_DATA_PATH, index=False)
    logger.info(f"Saved cleaned data to {PROCESSED_DATA_PATH}")
    logger.info(f"Final shape: {df.shape[0]:,} rows, {df.shape[1]} columns")


if __name__ == "__main__":
    main()
