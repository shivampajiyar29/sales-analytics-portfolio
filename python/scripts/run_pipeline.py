"""
run_pipeline.py
=====================================================================
Purpose
-------
Single entry point that runs the entire project pipeline end to end:
    1. Clean the raw data (Step 3)
    2. Load it into PostgreSQL (Step 5)
    3. Calculate KPIs and export to Excel (Step 7)
    4. Generate EDA charts (Step 7)

This is the script a reviewer (or a real scheduled job) runs to
regenerate every downstream artifact in this project from the raw
CSV, with one command, rather than remembering to run 4 scripts in
the right order. Each stage's own validation gates (Pandera schema
in clean_data.py, row-count/FK checks in load_to_postgres.py) still
apply exactly as they do when run individually -- this script adds
orchestration and a final summary, it doesn't weaken any check.

Usage
-----
    python python/scripts/run_pipeline.py

Prerequisites
-------------
- PostgreSQL running with the sales_analytics database created and
  the schema applied (sql/schema/01_create_tables.sql, 02_create_indexes.sql)
- .env configured (copy .env.example -> .env, fill in real credentials)
- Dependencies installed: pip install -r requirements.txt
"""

from __future__ import annotations

import logging
import subprocess
import sys
import time
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
LOG_PATH = PROJECT_ROOT / "logs" / "run_pipeline.log"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[logging.StreamHandler(sys.stdout), logging.FileHandler(LOG_PATH, mode="w")],
)
logger = logging.getLogger(__name__)

# Each stage is run as a subprocess (not imported and called directly)
# deliberately: this exercises each script exactly the way a person
# running it manually would, including its own __main__ guard, its
# own logging setup, and its own exit code -- catching integration
# issues a direct function call could mask.
STAGES = [
    ("Clean raw data", "python/scripts/clean_data.py"),
    ("Load into PostgreSQL", "python/scripts/load_to_postgres.py"),
    ("Calculate KPIs", "python/scripts/calculate_kpis.py"),
    ("Generate EDA charts", "python/scripts/eda_visualizations.py"),
]


def run_stage(name: str, script_path: str) -> float:
    """Run one pipeline stage as a subprocess. Raises if it fails --
    the whole pipeline stops at the first failing stage rather than
    continuing with a broken intermediate state, mirroring the
    same 'fail loudly, don't limp forward' principle used inside
    each individual script's own validation gates."""
    logger.info(f"{'='*70}")
    logger.info(f"STAGE: {name}")
    logger.info(f"{'='*70}")
    start = time.perf_counter()

    result = subprocess.run(
        [sys.executable, str(PROJECT_ROOT / script_path)],
        cwd=PROJECT_ROOT,
    )
    elapsed = time.perf_counter() - start

    if result.returncode != 0:
        logger.error(f"STAGE FAILED: {name} (exit code {result.returncode})")
        raise RuntimeError(
            f"Pipeline stopped at stage '{name}'. See {LOG_PATH} and the "
            f"stage's own log file in logs/ for details."
        )

    logger.info(f"Stage completed in {elapsed:.2f}s: {name}")
    return elapsed


def main() -> None:
    logger.info("Starting full pipeline run")
    total_start = time.perf_counter()
    stage_times = {}

    for name, script_path in STAGES:
        stage_times[name] = run_stage(name, script_path)

    total_elapsed = time.perf_counter() - total_start

    logger.info(f"{'='*70}")
    logger.info("PIPELINE COMPLETE")
    logger.info(f"{'='*70}")
    for name, elapsed in stage_times.items():
        logger.info(f"  {name:<30} {elapsed:>8.2f}s")
    logger.info(f"  {'TOTAL':<30} {total_elapsed:>8.2f}s")
    logger.info("")
    logger.info("Outputs:")
    logger.info("  - data/processed/orders_cleaned.csv")
    logger.info("  - PostgreSQL: globalmart schema, 4 tables loaded")
    logger.info("  - data/exports/kpi_summary.xlsx")
    logger.info("  - data/exports/charts/ (5 charts)")
    logger.info("")
    logger.info("Next: run 'pytest python/tests/' to confirm everything validates.")


if __name__ == "__main__":
    main()
