"""
test_contrast_checker.py
=====================================================================
Purpose
-------
Tests for the WCAG contrast ratio utility. Includes both known
reference values (black/white = 21:1, the maximum possible) and the
project's own palette findings, so the specific numbers claimed in
docs/powerbi/accessibility_checklist.md can never silently drift from
what the code actually computes.

Run with:
    pytest python/tests/test_contrast_checker.py -v
"""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from python.utils.contrast_checker import contrast_ratio, meets_wcag_aa  # noqa: E402


def test_black_on_white_is_maximum_contrast():
    """Black on white is the theoretical maximum WCAG contrast ratio: 21:1."""
    assert contrast_ratio("#000000", "#FFFFFF") == pytest.approx(21.0, abs=0.01)


def test_identical_colors_have_no_contrast():
    """A color against itself must always be exactly 1:1 (no contrast)."""
    assert contrast_ratio("#4C72B0", "#4C72B0") == pytest.approx(1.0, abs=0.001)


def test_contrast_ratio_is_symmetric():
    """Contrast ratio must not depend on which color is passed first."""
    assert contrast_ratio("#2E7D32", "#FFFFFF") == pytest.approx(
        contrast_ratio("#FFFFFF", "#2E7D32"), abs=0.001
    )


def test_project_palette_green_on_white_passes_aa():
    ratio = contrast_ratio("#2E7D32", "#FFFFFF")
    assert ratio == pytest.approx(5.13, abs=0.02)
    assert meets_wcag_aa(ratio) is True


def test_project_palette_red_on_white_passes_aa():
    ratio = contrast_ratio("#C62828", "#FFFFFF")
    assert ratio == pytest.approx(5.62, abs=0.02)
    assert meets_wcag_aa(ratio) is True


def test_project_palette_blue_on_kpi_card_bg_fails_normal_but_passes_large():
    """
    Locks in the real finding from docs/powerbi/accessibility_checklist.md:
    #4C72B0 on #EDF1F8 fails WCAG AA for normal text but passes for large
    text. If this ever starts passing normal-text (e.g. someone "fixes" the
    palette without updating the docs) or starts failing large-text, that's
    a signal the accessibility checklist's documented finding is now stale
    and needs to be revisited, not silently left inconsistent with the code.
    """
    ratio = contrast_ratio("#4C72B0", "#EDF1F8")
    assert ratio == pytest.approx(4.27, abs=0.02)
    assert meets_wcag_aa(ratio, large_text=False) is False
    assert meets_wcag_aa(ratio, large_text=True) is True


def test_wcag_aa_thresholds_are_correct():
    """3:1 and 4.5:1 are the exact WCAG AA boundary values -- confirms the
    function's threshold logic, not just its arithmetic."""
    assert meets_wcag_aa(4.5, large_text=False) is True
    assert meets_wcag_aa(4.49, large_text=False) is False
    assert meets_wcag_aa(3.0, large_text=True) is True
    assert meets_wcag_aa(2.99, large_text=True) is False
