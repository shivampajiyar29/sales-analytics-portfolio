"""
profile_raw_data.py
=====================================================================
Purpose
-------
Produce a factual, non-destructive profile of the raw Global Superstore
dataset BEFORE any cleaning decisions are made. This script never
modifies data — it only reads and reports.

Why this matters (real-world practice):
Every cleaning decision (how to handle nulls, which rows are
duplicates, whether a numeric column has outliers) should be based on
EVIDENCE from the actual data, not assumptions. This script is that
evidence-gathering step. The output feeds directly into
docs/data_quality_report.md, which then justifies every choice made in
clean_data.py (Step 3).

Usage
-----
    python python/scripts/profile_raw_data.py

Output
------
Prints a structured profiling report to stdout AND writes it to
logs/raw_data_profile.log for reference / inclusion in documentation.
"""

from __future__ import annotations

import logging
import sys
from pathlib import Path

import pandas as pd

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
# Paths are resolved relative to the project root so this script works
# regardless of which directory it's executed from.
PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_DATA_PATH = PROJECT_ROOT / "data" / "raw" / "global_superstore_orders_raw.csv"
LOG_PATH = PROJECT_ROOT / "logs" / "raw_data_profile.log"

# Configure logging to print to console AND save to a log file.
# Using logging (not print) is a production habit: logs are timestamped,
# leveled (INFO/WARNING/ERROR), and can be redirected/monitored later.
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler(LOG_PATH, mode="w", encoding="utf-8"),
    ],
)
logger = logging.getLogger(__name__)


def load_raw_data(path: Path) -> pd.DataFrame:
    """
    Load the raw CSV exactly as-is (no type coercion, no cleaning).

    We deliberately do NOT parse dates or set dtypes here — profiling
    must see the data in its rawest form to detect real-world issues
    like inconsistent date formats or numbers stored as text.
    """
    if not path.exists():
        raise FileNotFoundError(
            f"Raw data file not found at {path}. "
            "Confirm the dataset was downloaded to data/raw/."
        )
    df = pd.read_csv(path, encoding="latin1")  # source file uses extended-ASCII
    logger.info(f"Loaded raw file: {path.name}")
    return df


def profile_shape(df: pd.DataFrame) -> None:
    """Report row/column counts — the most basic sanity check."""
    logger.info("=" * 70)
    logger.info("1. SHAPE")
    logger.info("=" * 70)
    logger.info(f"Rows: {df.shape[0]:,} | Columns: {df.shape[1]}")


def profile_columns_and_dtypes(df: pd.DataFrame) -> None:
    """
    Report each column's inferred dtype.

    Why: pandas infers dtypes from raw text, and it's often WRONG in
    real data — e.g. a 'Postal Code' might load as float64 (with
    trailing .0) when it should be treated as text/string, since
    postal codes aren't used for arithmetic.
    """
    logger.info("=" * 70)
    logger.info("2. COLUMNS & INFERRED DTYPES")
    logger.info("=" * 70)
    for col, dtype in df.dtypes.items():
        logger.info(f"  {col:<20} {dtype}")


def profile_missing_values(df: pd.DataFrame) -> pd.DataFrame:
    """
    Report null counts and percentages per column.

    Why: nulls drive real cleaning decisions — e.g. do we drop rows,
    impute a value, or leave nulls and handle them in SQL? We need the
    actual percentages to decide, not guesses.
    """
    logger.info("=" * 70)
    logger.info("3. MISSING VALUES")
    logger.info("=" * 70)
    missing = df.isnull().sum()
    missing_pct = (missing / len(df) * 100).round(2)
    report = pd.DataFrame({"missing_count": missing, "missing_pct": missing_pct})
    report = report[report["missing_count"] > 0].sort_values(
        "missing_count", ascending=False
    )
    if report.empty:
        logger.info("No missing values detected in any column.")
    else:
        for col, row in report.iterrows():
            logger.info(
                f"  {col:<20} {int(row['missing_count']):>6,} missing "
                f"({row['missing_pct']}%)"
            )
    return report


def profile_duplicates(df: pd.DataFrame) -> None:
    """
    Report exact duplicate rows and duplicate Row IDs (the dataset's
    stated primary key).

    Why two checks: a fully duplicate row is unambiguous. But a
    duplicate 'Row ID' with DIFFERENT other values is a data integrity
    problem — it means the assumed primary key isn't actually unique,
    which changes how we design the database schema.
    """
    logger.info("=" * 70)
    logger.info("4. DUPLICATES")
    logger.info("=" * 70)
    exact_dupes = df.duplicated().sum()
    logger.info(f"Fully duplicate rows: {exact_dupes:,}")

    if "Row ID" in df.columns:
        id_dupes = df["Row ID"].duplicated().sum()
        logger.info(f"Duplicate 'Row ID' values: {id_dupes:,}")


def profile_numeric_columns(df: pd.DataFrame) -> None:
    """
    Report descriptive statistics and flag potential outliers for key
    numeric business columns using the IQR (interquartile range) method.

    Why IQR and not just min/max: retail data legitimately has extreme
    values (a $10,000 bulk order is real, not an error). IQR flags
    statistical outliers for REVIEW, not automatic removal — a human
    (or documented business rule) decides what to do with them later.
    """
    logger.info("=" * 70)
    logger.info("5. NUMERIC COLUMN STATISTICS & OUTLIER FLAGS")
    logger.info("=" * 70)
    numeric_cols = ["Sales", "Quantity", "Discount", "Profit", "Shipping Cost"]
    numeric_cols = [c for c in numeric_cols if c in df.columns]

    for col in numeric_cols:
        series = df[col]
        q1, q3 = series.quantile(0.25), series.quantile(0.75)
        iqr = q3 - q1
        lower_bound, upper_bound = q1 - 1.5 * iqr, q3 + 1.5 * iqr
        outliers = series[(series < lower_bound) | (series > upper_bound)]

        logger.info(f"\n  Column: {col}")
        logger.info(
            f"    min={series.min():.2f}  max={series.max():.2f}  "
            f"mean={series.mean():.2f}  median={series.median():.2f}"
        )
        logger.info(
            f"    IQR bounds: [{lower_bound:.2f}, {upper_bound:.2f}]  "
            f"-> {len(outliers):,} statistical outliers "
            f"({len(outliers) / len(df) * 100:.2f}% of rows)"
        )


def profile_categorical_columns(df: pd.DataFrame) -> None:
    """
    Report cardinality (unique value count) for key categorical
    columns, and print value samples for low-cardinality ones.

    Why: this tells us which columns are safe to normalize into
    lookup/dimension tables (low cardinality: Region, Segment,
    Category) vs. which stay as free-text attributes (high
    cardinality: Customer Name, Product Name).
    """
    logger.info("=" * 70)
    logger.info("6. CATEGORICAL COLUMN CARDINALITY")
    logger.info("=" * 70)
    categorical_candidates = [
        "Ship Mode", "Segment", "Country", "Market", "Region",
        "Category", "Sub-Category", "Order Priority",
    ]
    for col in categorical_candidates:
        if col not in df.columns:
            continue
        n_unique = df[col].nunique()
        logger.info(f"  {col:<15} {n_unique:>4} unique values")
        if n_unique <= 10:
            logger.info(f"      -> {sorted(df[col].dropna().unique().tolist())}")


def profile_date_columns(df: pd.DataFrame) -> None:
    """
    Report the raw (unparsed) format and range of date columns, and
    flag rows where Ship Date is earlier than Order Date (a logical
    impossibility that must be caught before loading to the database).
    """
    logger.info("=" * 70)
    logger.info("7. DATE COLUMNS")
    logger.info("=" * 70)
    for col in ["Order Date", "Ship Date"]:
        if col not in df.columns:
            continue
        logger.info(f"  {col} sample raw values: {df[col].head(3).tolist()}")

    if "Order Date" in df.columns and "Ship Date" in df.columns:
        # NOTE: initial profiling runs assumed US-style MM/DD/YYYY and
        # silently failed to parse ANY row (102,580 unparseable values
        # across both columns -- effectively 100%). Inspecting the raw
        # sample values above revealed the true format is DD-MM-YYYY
        # (hyphen-separated, day first). This is a good example of why
        # profiling must be re-run and validated, not assumed correct
        # on the first attempt -- silently wrong dates would have broken
        # every time-based KPI (YoY growth, monthly trends, etc.).
        order_dates = pd.to_datetime(df["Order Date"], format="%d-%m-%Y", errors="coerce")
        ship_dates = pd.to_datetime(df["Ship Date"], format="%d-%m-%Y", errors="coerce")
        illogical = (ship_dates < order_dates).sum()
        unparseable = order_dates.isna().sum() + ship_dates.isna().sum()
        logger.info(f"  Rows where Ship Date < Order Date (illogical): {illogical:,}")
        logger.info(f"  Unparseable date values (both columns combined): {unparseable:,}")
        logger.info(
            f"  Order Date range: {order_dates.min().date()} to {order_dates.max().date()}"
        )


def profile_business_logic(df: pd.DataFrame) -> None:
    """
    Check business-rule consistency that's specific to this domain,
    not generic data quality:
      - Negative Sales or Quantity (shouldn't exist for an order line)
      - Discount outside a valid 0-1 proportion range
      - Profit magnitude far exceeding Sales (possible data entry error)
    """
    logger.info("=" * 70)
    logger.info("8. BUSINESS LOGIC CHECKS")
    logger.info("=" * 70)

    if "Sales" in df.columns:
        neg_sales = (df["Sales"] < 0).sum()
        logger.info(f"  Rows with negative Sales: {neg_sales:,}")

    if "Quantity" in df.columns:
        neg_qty = (df["Quantity"] <= 0).sum()
        logger.info(f"  Rows with Quantity <= 0: {neg_qty:,}")

    if "Discount" in df.columns:
        bad_discount = ((df["Discount"] < 0) | (df["Discount"] > 1)).sum()
        logger.info(f"  Rows with Discount outside [0,1]: {bad_discount:,}")

    if "Profit" in df.columns and "Sales" in df.columns:
        # Profit larger in magnitude than Sales is suspicious (though
        # not impossible with high shipping costs on heavy discounts).
        suspicious = (df["Profit"].abs() > df["Sales"].abs() * 2).sum()
        logger.info(
            f"  Rows where |Profit| > 2x |Sales| (flag for review): {suspicious:,}"
        )


def main() -> None:
    df = load_raw_data(RAW_DATA_PATH)
    profile_shape(df)
    profile_columns_and_dtypes(df)
    profile_missing_values(df)
    profile_duplicates(df)
    profile_numeric_columns(df)
    profile_categorical_columns(df)
    profile_date_columns(df)
    profile_business_logic(df)
    logger.info("=" * 70)
    logger.info(f"Profiling complete. Full log saved to: {LOG_PATH}")
    logger.info("=" * 70)


if __name__ == "__main__":
    main()
