"""
contrast_checker.py
=====================================================================
Purpose
-------
Compute WCAG 2.1 contrast ratios for hex color pairs. This is the
tested, reusable version of the one-off calculation used to produce
the numbers in docs/powerbi/accessibility_checklist.md -- so those
numbers are backed by executable code (and a regression test),
not a manual calculation that could go stale or be miscopied if the
palette in docs/visualization_guidelines.md ever changes.

Usage
-----
    from python.utils.contrast_checker import contrast_ratio, meets_wcag_aa

    ratio = contrast_ratio("#2E7D32", "#FFFFFF")
    meets_wcag_aa(ratio, large_text=False)  # -> True/False
"""

from __future__ import annotations


def _linearize(channel: float) -> float:
    """Convert an sRGB channel (0-1) to linear light, per the WCAG formula."""
    return channel / 12.92 if channel <= 0.03928 else ((channel + 0.055) / 1.055) ** 2.4


def _relative_luminance(hex_color: str) -> float:
    """WCAG relative luminance for a hex color string like '#4C72B0'."""
    hex_color = hex_color.lstrip("#")
    r, g, b = (int(hex_color[i:i + 2], 16) / 255 for i in (0, 2, 4))
    r, g, b = _linearize(r), _linearize(g), _linearize(b)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast_ratio(color_a: str, color_b: str) -> float:
    """
    WCAG contrast ratio between two hex colors, ranging from 1:1 (no
    contrast) to 21:1 (black on white, maximum possible contrast).
    """
    l1, l2 = _relative_luminance(color_a), _relative_luminance(color_b)
    lighter, darker = max(l1, l2), min(l1, l2)
    return (lighter + 0.05) / (darker + 0.05)


def meets_wcag_aa(ratio: float, large_text: bool = False) -> bool:
    """WCAG AA requires 4.5:1 for normal text, 3:1 for large text
    (>=24px regular or >=18.66px bold)."""
    return ratio >= (3.0 if large_text else 4.5)


if __name__ == "__main__":
    # Reproduces the exact numbers reported in
    # docs/powerbi/accessibility_checklist.md
    palette_pairs = [
        ("Green text on white", "#2E7D32", "#FFFFFF"),
        ("Red text on white", "#C62828", "#FFFFFF"),
        ("White text on primary blue", "#FFFFFF", "#4C72B0"),
        ("Primary blue text on white", "#4C72B0", "#FFFFFF"),
        ("Primary blue text on KPI card bg", "#4C72B0", "#EDF1F8"),
        ("Green text on KPI card bg", "#2E7D32", "#EDF1F8"),
    ]
    for name, fg, bg in palette_pairs:
        r = contrast_ratio(fg, bg)
        print(f"{name:<35} {r:.2f}:1  "
              f"normal-text={'PASS' if meets_wcag_aa(r) else 'FAIL'}  "
              f"large-text={'PASS' if meets_wcag_aa(r, large_text=True) else 'FAIL'}")
