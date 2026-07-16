"""
test_clean_data.py
=====================================================================
Purpose
-------
Unit tests for individual cleaning functions in clean_data.py. Each
test uses a small, hand-built dataframe (not the full 51K-row file) so
tests run fast and each one isolates a single transformation.

Run with:
    pytest python/tests/test_clean_data.py -v
"""

import pandas as pd
import pytest
import sys
from pathlib import Path

# Allow importing clean_data.py directly from python/scripts/
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from clean_data import (
    clean_postal_code,
    parse_date_columns,
    standardize_column_names,
    strip_whitespace_from_text_columns,
    validate_no_duplicate_row_ids,
)


def test_standardize_column_names_converts_to_snake_case():
    df = pd.DataFrame({"Row ID": [1], "Sub-Category": ["Chairs"]})
    result = standardize_column_names(df)
    assert "row_id" in result.columns
    assert "sub_category" in result.columns
    assert "Row ID" not in result.columns


def test_parse_date_columns_handles_day_first_format():
    df = pd.DataFrame({
        "order_date": ["31-07-2012"],
        "ship_date": ["01-08-2012"],
    })
    result = parse_date_columns(df)
    assert result["order_date"].iloc[0] == pd.Timestamp("2012-07-31")
    assert result["ship_date"].iloc[0] == pd.Timestamp("2012-08-01")


def test_clean_postal_code_restores_leading_zeros():
    """Regression test: pandas loads '02108' as float64 2108.0,
    silently dropping the leading zero. clean_postal_code must
    restore it, not just cast to string."""
    df = pd.DataFrame({"postal_code": [2108.0, 10024.0]})
    result = clean_postal_code(df)
    assert result["postal_code"].iloc[0] == "02108"
    assert result["postal_code"].iloc[1] == "10024"


def test_clean_postal_code_preserves_nulls_without_imputing():
    """Postal code is legitimately missing for most non-US rows.
    We must NEVER fabricate a value for a null."""
    df = pd.DataFrame({"postal_code": [2108.0, None]})
    result = clean_postal_code(df)
    assert pd.isna(result["postal_code"].iloc[1])


def test_strip_whitespace_removes_leading_and_trailing_spaces():
    df = pd.DataFrame({"segment": [" Consumer ", "Corporate"]})
    result = strip_whitespace_from_text_columns(df)
    assert result["segment"].iloc[0] == "Consumer"


def test_validate_no_duplicate_row_ids_passes_on_unique_ids():
    df = pd.DataFrame({"row_id": [1, 2, 3]})
    validate_no_duplicate_row_ids(df)  # should not raise


def test_validate_no_duplicate_row_ids_raises_on_duplicates():
    df = pd.DataFrame({"row_id": [1, 1, 2]})
    with pytest.raises(ValueError, match="duplicate row_id"):
        validate_no_duplicate_row_ids(df)
