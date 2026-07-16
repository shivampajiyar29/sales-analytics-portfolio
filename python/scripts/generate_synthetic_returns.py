"""
generate_synthetic_returns.py
=====================================================================
!! READ THIS BEFORE USING THIS DATA IN ANY ANALYSIS, DASHBOARD, OR !!
!! CLAIM ABOUT GLOBALMART'S ACTUAL RETURN BEHAVIOR.                !!

WHAT THIS SCRIPT DOES
----------------------
The public Global Superstore dataset we sourced (data/raw/) does NOT
include a Returns table that can be reliably joined to our Orders
data -- the only public "Returns" file discoverable for this dataset
uses a different, incompatible Order ID scheme (see
docs/data_quality_report.md, Finding 8, for the full investigation).

To satisfy the project's schema requirement (a Returns table normalized
against real Order IDs), this script GENERATES a synthetic Returns
table:
  - It randomly samples a subset of REAL order_ids from our cleaned
    Orders data.
  - It flags them as "returned" at an approximate rate (2.1%) that
    matches a rate independently reported for this same public
    dataset elsewhere (1,079 of 51,290 rows in at least one published
    reference -- see citation below).
  - It uses a FIXED random seed so the output is reproducible.

WHY THIS MATTERS -- DO NOT SKIP THIS SECTION
----------------------------------------------
Every row this script produces is clearly and permanently marked:
  1. The output filename itself: returns_SYNTHETIC.csv
  2. An `is_synthetic` column set to True on every row (so it survives
     any CSV-to-database load and can be filtered/labeled downstream)
  3. A `data_source` column documenting the generation method
  4. This docstring, plus docs/data/RETURNS_DATA_DISCLOSURE.md

If you are reading this in an interview setting: this is the honest
answer. This portfolio project does NOT claim GlobalMart's real return
rate is 2.1% -- it discloses that no real Returns data was available
for the sourced dataset, and demonstrates the schema design and SQL
analysis pattern using clearly-labeled synthetic data instead. Passing
synthetic data off as real would be a serious data integrity failure,
and the entire point of building this table with a documented
methodology is to demonstrate awareness of that risk, not to hide it.

Source for the ~2.1% return rate reference:
  A separately published Global Superstore Excel workbook reports a
  Returns sheet with 1,079 rows against 51,290 Orders rows
  (1,079 / 51,290 ≈ 2.1%). We use this only as a plausible order of
  magnitude, not as a verified fact about this specific dataset --
  hence "synthetic," not "estimated" or "imputed."

Usage
-----
    python python/scripts/generate_synthetic_returns.py
"""

from __future__ import annotations

import logging
import sys
from pathlib import Path

import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[2]
CLEANED_ORDERS_PATH = PROJECT_ROOT / "data" / "processed" / "orders_cleaned.csv"
OUTPUT_PATH = PROJECT_ROOT / "data" / "processed" / "returns_SYNTHETIC.csv"
LOG_PATH = PROJECT_ROOT / "logs" / "generate_synthetic_returns.log"

# Fixed seed -- makes this script's output 100% reproducible. Anyone
# who clones this repo and re-runs it gets the exact same synthetic
# rows, which matters for reproducibility of every downstream query
# and dashboard number built on top of it.
RANDOM_SEED = 42

# Approximate rate referenced above. Documented as a plausible order
# of magnitude, not a verified fact -- see docstring.
SYNTHETIC_RETURN_RATE = 0.021

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler(LOG_PATH, mode="w", encoding="utf-8"),
    ],
)
logger = logging.getLogger(__name__)


def load_cleaned_orders(path: Path) -> pd.DataFrame:
    if not path.exists():
        raise FileNotFoundError(
            f"{path} not found. Run clean_data.py first to produce "
            "orders_cleaned.csv before generating synthetic returns."
        )
    df = pd.read_csv(path, dtype={"postal_code": str})
    logger.info(f"Loaded cleaned orders: {df.shape[0]:,} rows")
    return df


def generate_synthetic_returns(orders_df: pd.DataFrame) -> pd.DataFrame:
    """
    Sample a subset of REAL, distinct order_ids and mark them returned.

    Note: Returns apply at the ORDER level (a customer returns an
    entire order), not the line-item level, so we sample from unique
    order_ids rather than every row.
    """
    rng = np.random.default_rng(RANDOM_SEED)

    unique_orders = orders_df[["order_id", "market"]].drop_duplicates(
        subset="order_id"
    )
    n_orders = len(unique_orders)
    n_returned = int(round(n_orders * SYNTHETIC_RETURN_RATE))

    returned_indices = rng.choice(n_orders, size=n_returned, replace=False)
    returned_orders = unique_orders.iloc[returned_indices].copy()

    returned_orders["returned"] = True
    returned_orders["is_synthetic"] = True
    returned_orders["data_source"] = (
        f"SYNTHETIC - randomly sampled at {SYNTHETIC_RETURN_RATE:.1%} rate "
        f"(seed={RANDOM_SEED}); see docs/data/RETURNS_DATA_DISCLOSURE.md"
    )

    logger.info(
        f"Generated {n_returned:,} synthetic returns from "
        f"{n_orders:,} unique orders ({SYNTHETIC_RETURN_RATE:.1%} rate)"
    )
    return returned_orders[["order_id", "market", "returned", "is_synthetic", "data_source"]]


def main() -> None:
    orders_df = load_cleaned_orders(CLEANED_ORDERS_PATH)
    returns_df = generate_synthetic_returns(orders_df)

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    returns_df.to_csv(OUTPUT_PATH, index=False)
    logger.info(f"Saved SYNTHETIC returns data to {OUTPUT_PATH}")
    logger.info(
        "REMINDER: this file is synthetic. Every row is labeled "
        "is_synthetic=True and data_source describes the generation "
        "method. See docs/data/RETURNS_DATA_DISCLOSURE.md."
    )


if __name__ == "__main__":
    main()
