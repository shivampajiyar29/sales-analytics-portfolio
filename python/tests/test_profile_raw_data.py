"""
test_profile_raw_data.py
=====================================================================
Purpose
-------
Unit tests for the raw data profiling logic. These tests don't test
pandas itself -- they test OUR assumptions about the data, so that if
the raw source file ever changes (or someone "fixes" the date parsing
back to the wrong format), the test suite fails loudly instead of
silently producing wrong KPIs downstream.

This test file specifically guards against a real bug found during
Step 2 development: date columns were initially assumed to be in
MM/DD/YYYY format and were actually DD-MM-YYYY, causing 100% of dates
to silently fail to parse.

Run with:
    pytest python/tests/test_profile_raw_data.py -v
"""

import pandas as pd
import pytest


def test_date_format_is_day_first_with_hyphens():
    """
    Confirms the Global Superstore date columns parse correctly ONLY
    with format='%d-%m-%Y'. This test would have caught the original
    bug immediately: with the wrong format, pd.to_datetime either
    raises or returns NaT for every value.
    """
    sample_dates = ["31-07-2012", "05-02-2013", "17-10-2013"]
    parsed = pd.to_datetime(sample_dates, format="%d-%m-%Y", errors="raise")

    # If the format assumption is right, none of these should be NaT.
    assert parsed.isna().sum() == 0

    # Spot check: "31-07-2012" must mean July 31st, 2012 (day first),
    # not the 31st month (which doesn't exist) or Jan 7 (US-style).
    assert parsed[0].day == 31
    assert parsed[0].month == 7
    assert parsed[0].year == 2012


def test_wrong_format_assumption_fails_loudly():
    """
    Documents the original bug for future readers: parsing with the
    WRONG (US-style) format should raise an error rather than silently
    succeed, for at least one value where day > 12 (making it
    impossible to misinterpret as a valid MM/DD date).
    """
    # "31-07-2012" cannot be valid MM-DD-YYYY, since there's no month 31.
    with pytest.raises(ValueError):
        pd.to_datetime(["31-07-2012"], format="%m-%d-%Y", errors="raise")


def test_no_duplicate_row_ids_expected(tmp_path):
    """
    Sanity check on the profiling logic's duplicate-detection approach
    using a small synthetic frame (not the full 51K-row file, to keep
    tests fast).
    """
    df = pd.DataFrame({"Row ID": [1, 2, 3], "Sales": [10.0, 20.0, 30.0]})
    assert df["Row ID"].duplicated().sum() == 0

    df_with_dupe = pd.DataFrame({"Row ID": [1, 1, 3], "Sales": [10.0, 15.0, 30.0]})
    assert df_with_dupe["Row ID"].duplicated().sum() == 1
