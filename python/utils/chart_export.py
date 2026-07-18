"""
chart_export.py
=====================================================================
Purpose
-------
A single, reusable utility for saving every chart this project
generates -- matplotlib OR Plotly -- to data/exports/charts/, with a
consistent naming convention, consistent styling applied
automatically, and a log line confirming what was saved and where.

Why this exists as shared code rather than repeated in every script:
without a shared export function, every EDA/KPI script would
reimplement its own "plt.savefig(...)" call with slightly different
paths, DPI settings, or naming -- which is exactly the kind of
inconsistency docs/visualization_guidelines.md exists to prevent.
Centralizing it here means the guideline is enforced in code, not
just in a document someone might forget to follow.

Usage
-----
    from python.utils.chart_export import save_matplotlib_chart, save_plotly_chart

    fig, ax = plt.subplots()
    ax.plot(...)
    save_matplotlib_chart(fig, "executive_yoy_revenue_growth")

    fig = px.scatter(...)
    save_plotly_chart(fig, "customer_revenue_vs_margin")
"""

from __future__ import annotations

import logging
from pathlib import Path

logger = logging.getLogger(__name__)

PROJECT_ROOT = Path(__file__).resolve().parents[2]
CHARTS_DIR = PROJECT_ROOT / "data" / "exports" / "charts"

# Colors and sizing standard from docs/visualization_guidelines.md --
# defined once here so every chart in the project uses the identical
# palette, rather than each script picking its own colors.
PALETTE = {
    "primary": "#4C72B0",
    "positive": "#2E7D32",
    "negative": "#C62828",
    "category_technology": "#4C72B0",
    "category_furniture": "#DD8452",
    "category_office_supplies": "#55A868",
    "gridline": "#E0E0E0",
}

DEFAULT_DPI = 150  # high enough for README embedding, without huge file sizes


def _ensure_charts_dir() -> None:
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)


def _display_path(path: Path) -> str:
    """Format a path for logging, relative to PROJECT_ROOT when possible.
    Falls back to the absolute path otherwise -- a real bug found while
    writing tests for this module: the original code assumed
    relative_to() would always succeed, which broke when a test
    redirected CHARTS_DIR outside PROJECT_ROOT."""
    try:
        return str(path.relative_to(PROJECT_ROOT))
    except ValueError:
        return str(path)


def save_matplotlib_chart(fig, name: str, dpi: int = DEFAULT_DPI) -> Path:
    """
    Save a matplotlib Figure to data/exports/charts/{name}.png.

    Applies the project's standard export settings (DPI, tight
    bounding box so titles/labels aren't clipped) rather than relying
    on each caller to remember these settings.
    """
    _ensure_charts_dir()
    output_path = CHARTS_DIR / f"{name}.png"
    fig.savefig(output_path, dpi=dpi, bbox_inches="tight", facecolor="white")
    logger.info(f"Saved matplotlib chart: {_display_path(output_path)}")
    return output_path


def save_plotly_chart(fig, name: str, also_save_static: bool = True) -> Path:
    """
    Save a Plotly Figure to data/exports/charts/{name}.html (always,
    since Plotly's interactivity is the point of using it over
    matplotlib) and optionally also a static .png (useful for
    embedding in a README, where interactive HTML won't render).

    Note: static image export requires the 'kaleido' package. If it's
    not installed, we log a warning and continue rather than crashing
    the whole pipeline over an optional export format.
    """
    _ensure_charts_dir()
    html_path = CHARTS_DIR / f"{name}.html"
    # include_plotlyjs='cdn' loads Plotly's JS library from a CDN at
    # view-time instead of embedding the full ~4.7MB library inline in
    # every single HTML file. This shrinks each export from ~4.7MB to
    # a few KB, making it reasonable to track these files in Git as
    # portfolio evidence. Tradeoff: viewing the chart requires an
    # internet connection (a non-issue for a portfolio artifact meant
    # to be viewed via GitHub/browser, which already needs one).
    fig.write_html(html_path, include_plotlyjs="cdn")
    logger.info(f"Saved interactive Plotly chart: {_display_path(html_path)}")

    if also_save_static:
        png_path = CHARTS_DIR / f"{name}.png"
        try:
            fig.write_image(png_path, scale=2)
            logger.info(f"Saved static Plotly chart: {_display_path(png_path)}")
        except Exception as e:
            logger.warning(
                f"Could not save static PNG for '{name}' (requires the "
                f"'kaleido' package): {e}"
            )
    return html_path


def apply_matplotlib_style():
    """
    Apply the project's standard matplotlib style (gridlines, palette)
    globally. Called once at the top of any script generating
    matplotlib charts, so every chart in the project looks consistent
    without repeating style code in each plotting function.
    """
    import matplotlib.pyplot as plt

    plt.rcParams.update({
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "axes.grid": True,
        "grid.color": PALETTE["gridline"],
        "grid.linewidth": 0.6,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "font.size": 11,
        "axes.titlesize": 13,
        "axes.titleweight": "bold",
    })
