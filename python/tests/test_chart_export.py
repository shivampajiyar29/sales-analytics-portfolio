"""
test_chart_export.py
=====================================================================
Purpose
-------
Smoke tests confirming the chart export utility actually writes
files to disk (not just that plotting code runs without error --
those are different guarantees). Uses small synthetic figures, not
the full database, to keep tests fast and independent of DB state.

Run with:
    pytest python/tests/test_chart_export.py -v
"""

import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")  # non-interactive backend, required in a headless test environment
import matplotlib.pyplot as plt
import plotly.express as px
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from python.utils.chart_export import PALETTE, save_matplotlib_chart, save_plotly_chart  # noqa: E402


def test_save_matplotlib_chart_creates_a_real_file(tmp_path, monkeypatch):
    import python.utils.chart_export as chart_export
    monkeypatch.setattr(chart_export, "CHARTS_DIR", tmp_path)

    fig, ax = plt.subplots()
    ax.plot([1, 2, 3], [1, 4, 9])
    output_path = save_matplotlib_chart(fig, "test_chart")
    plt.close(fig)

    assert output_path.exists()
    assert output_path.suffix == ".png"
    assert output_path.stat().st_size > 0  # not just an empty file


def test_save_plotly_chart_creates_a_real_html_file(tmp_path, monkeypatch):
    import python.utils.chart_export as chart_export
    monkeypatch.setattr(chart_export, "CHARTS_DIR", tmp_path)

    fig = px.scatter(x=[1, 2, 3], y=[1, 4, 9])
    output_path = save_plotly_chart(fig, "test_plotly_chart", also_save_static=False)

    assert output_path.exists()
    assert output_path.suffix == ".html"
    content = output_path.read_text()
    assert "plotly" in content.lower()  # confirms it's a real Plotly HTML export, not a stub


def test_palette_reserves_red_green_for_performance_signaling_only():
    """
    Guards the rule from docs/visualization_guidelines.md: red/green
    are reserved for negative/positive performance signaling and must
    NOT be reused as arbitrary category colors.
    """
    category_colors = {k: v for k, v in PALETTE.items() if k.startswith("category_")}
    assert PALETTE["negative"] not in category_colors.values()
    assert PALETTE["positive"] not in category_colors.values()
