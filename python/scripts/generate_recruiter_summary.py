"""
generate_recruiter_summary.py
=====================================================================
Purpose
-------
Generates a one-page PDF project summary for recruiters/hiring
managers -- a scannable artifact distinct from the README, meant to
be attached to an application or shared directly rather than
requiring someone to browse a GitHub repo.

Uses the project's established color palette
(docs/visualization_guidelines.md) for visual consistency with every
other artifact in this project.

Usage
-----
    python python/scripts/generate_recruiter_summary.py
"""

from __future__ import annotations

from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    Flowable, HRFlowable, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle,
)

PROJECT_ROOT = Path(__file__).resolve().parents[2]
OUTPUT_PATH = PROJECT_ROOT / "docs" / "GlobalMart_Analytics_Project_Summary.pdf"

PRIMARY = colors.HexColor("#4C72B0")
GRAY = colors.HexColor("#555555")
LIGHT_BG = colors.HexColor("#EDF1F8")


class ColorBar(Flowable):
    def __init__(self, width, height, color):
        super().__init__()
        self.width, self.height, self.color = width, height, color

    def draw(self):
        self.canv.setFillColor(self.color)
        self.canv.rect(0, 0, self.width, self.height, fill=1, stroke=0)


def build_styles():
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(
        "TitleCustom", fontName="Helvetica-Bold", fontSize=20,
        textColor=PRIMARY, spaceAfter=2,
    ))
    styles.add(ParagraphStyle(
        "Tagline", fontName="Helvetica", fontSize=10.5,
        textColor=GRAY, spaceAfter=10,
    ))
    styles.add(ParagraphStyle(
        "SectionHeader", fontName="Helvetica-Bold", fontSize=11.5,
        textColor=PRIMARY, spaceBefore=10, spaceAfter=4,
    ))
    styles.add(ParagraphStyle(
        "Body", fontName="Helvetica", fontSize=9, leading=12.5,
        textColor=colors.HexColor("#222222"),
    ))
    styles.add(ParagraphStyle(
        "BulletCustom", parent=styles["Body"], leftIndent=10, spaceAfter=3,
    ))
    styles.add(ParagraphStyle(
        "StatNumber", fontName="Helvetica-Bold", fontSize=15,
        textColor=PRIMARY, alignment=1,
    ))
    styles.add(ParagraphStyle(
        "StatLabel", fontName="Helvetica", fontSize=7.5,
        textColor=GRAY, alignment=1,
    ))
    return styles


def build_stat_bar(styles):
    stats = [
        ("$12.6M", "Revenue Analyzed"),
        ("30", "SQL Queries"),
        ("41", "Automated Tests"),
        ("12", "DAX Measures"),
        ("7", "Dashboard Pages"),
    ]
    row = []
    for number, label in stats:
        cell = Table(
            [[Paragraph(number, styles["StatNumber"])], [Paragraph(label, styles["StatLabel"])]],
            colWidths=[1.4 * inch],
        )
        row.append(cell)
    t = Table([row], colWidths=[1.4 * inch] * 5)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), LIGHT_BG),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
        ("BOX", (0, 0), (-1, -1), 0.5, colors.HexColor("#CCCCCC")),
        ("INNERGRID", (0, 0), (-1, -1), 0.5, colors.white),
    ]))
    return t


def build_document():
    styles = build_styles()
    doc = SimpleDocTemplate(
        str(OUTPUT_PATH), pagesize=letter,
        topMargin=0.5 * inch, bottomMargin=0.5 * inch,
        leftMargin=0.6 * inch, rightMargin=0.6 * inch,
    )
    story = []

    story.append(Paragraph("GlobalMart Sales &amp; Business Analytics Platform", styles["TitleCustom"]))
    story.append(Paragraph(
        "End-to-end analytics engineering: PostgreSQL data warehouse -&gt; 30 SQL queries -&gt; "
        "Python-validated KPIs -&gt; 7-page Power BI dashboard, with every number "
        "cross-checked across all three tools.",
        styles["Tagline"],
    ))
    story.append(build_stat_bar(styles))
    story.append(Spacer(1, 8))

    story.append(Paragraph("THE PROBLEM", styles["SectionHeader"]))
    story.append(Paragraph(
        "A mid-size retailer (GlobalMart, a realistic fictional scenario) had no single "
        "source of truth for sales performance -- different teams tracked different "
        "numbers with no way to reconcile them. This project builds that source of truth "
        "from raw data through to an interactive dashboard.",
        styles["Body"],
    ))

    story.append(Paragraph("THE HEADLINE FINDING", styles["SectionHeader"]))
    story.append(Paragraph(
        "Orders discounted above 20% run a <b>-51.27% profit margin</b> -- the 30%+ "
        "discount bracket alone accounts for an estimated <b>$793,530 in lost profit "
        "in 2014</b>, more than half of total company profit that year. This became "
        "the #1 of 10 prioritized, dollar-quantified business recommendations.",
        styles["Body"],
    ))

    story.append(Paragraph("ARCHITECTURE &amp; METHODOLOGY", styles["SectionHeader"]))
    for line in [
        "<b>Data pipeline:</b> Pandas + Pandera schema validation catches real bugs (a date-format assumption, a quote-escaping ETL bug) before they reach the database.",
        "<b>Database:</b> Normalized PostgreSQL star schema -- surrogate keys used specifically where testing the real data proved a natural key wasn't reliable, not by default.",
        "<b>Cross-validation:</b> Every KPI is independently computed in SQL AND Python and confirmed to match exactly -- not calculated once and trusted.",
        "<b>Dashboard design discipline:</b> ~40% of originally-planned Power BI visuals were deliberately cut, each with a documented reason (duplicate insight, low actionability, or a real tool limitation found and worked around).",
    ]:
        story.append(Paragraph(f"&bull; {line}", styles["BulletCustom"]))

    story.append(Paragraph("TECH STACK", styles["SectionHeader"]))
    story.append(Paragraph(
        "Python (Pandas, NumPy, Pandera, Matplotlib, Plotly) &nbsp;|&nbsp; PostgreSQL &amp; SQLAlchemy "
        "&nbsp;|&nbsp; Power BI Desktop (DAX, Power Query) &nbsp;|&nbsp; pytest (41 tests) &nbsp;|&nbsp; Git/GitHub "
        "&mdash; entirely free tools, fully reproducible.",
        styles["Body"],
    ))

    story.append(Paragraph("KEY BUSINESS INSIGHTS", styles["SectionHeader"]))
    for line in [
        "Two top-20 lifetime-revenue customers are actually unprofitable -- revenue rank alone is a misleading loyalty signal.",
        "Revenue growth (+18-27% YoY) came entirely from order volume; Average Order Value stayed flat (~$500) across 4 years.",
        "The top 10% of products generate 50.73% of total revenue -- verified directly against the database, not assumed.",
        "EMEA is the fastest-growing region (+47.4% YoY) despite being one of the smaller markets by absolute revenue.",
    ]:
        story.append(Paragraph(f"&bull; {line}", styles["BulletCustom"]))

    story.append(Spacer(1, 6))
    story.append(HRFlowable(width="100%", thickness=0.75, color=colors.HexColor("#CCCCCC")))
    story.append(Spacer(1, 4))
    story.append(Paragraph(
        "Full project, source code, and documentation: "
        "<a href='https://github.com/YOUR-USERNAME/sales-analytics-portfolio' color='#4C72B0'>"
        "github.com/YOUR-USERNAME/sales-analytics-portfolio</a> "
        "&mdash; replace with your actual repo URL before sending.",
        styles["Body"],
    ))

    doc.build(story)
    print(f"Saved: {OUTPUT_PATH}")


if __name__ == "__main__":
    build_document()
