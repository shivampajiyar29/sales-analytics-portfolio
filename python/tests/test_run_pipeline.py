"""
test_run_pipeline.py
=====================================================================
Purpose
-------
A lightweight structural test for the pipeline orchestrator --
confirms every stage script it references actually exists on disk.
Deliberately does NOT re-run the full ~37-second pipeline as part of
the fast unit test suite; that was exercised manually and confirmed
working end-to-end during development, but a full run belongs in a
slower integration/CI stage, not the fast feedback loop every
`pytest` invocation should stay in.

Run with:
    pytest python/tests/test_run_pipeline.py -v
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from python.scripts.run_pipeline import STAGES, PROJECT_ROOT  # noqa: E402


def test_all_stage_scripts_exist():
    for name, script_path in STAGES:
        full_path = PROJECT_ROOT / script_path
        assert full_path.exists(), f"Stage '{name}' references a missing script: {script_path}"


def test_stages_are_in_correct_dependency_order():
    """Cleaning must precede loading; loading must precede KPI
    calculation (which reads from the database the load stage
    populates)."""
    stage_names = [name for name, _ in STAGES]
    assert stage_names.index("Clean raw data") < stage_names.index("Load into PostgreSQL")
    assert stage_names.index("Load into PostgreSQL") < stage_names.index("Calculate KPIs")


def test_exactly_four_stages_defined():
    """Documents the expected pipeline shape -- if a stage is ever
    added or removed, this test forces a deliberate update rather
    than a silent change."""
    assert len(STAGES) == 4
