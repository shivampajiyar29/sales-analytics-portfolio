"""
benchmark_queries.py
=====================================================================
Purpose
-------
Parse every business query out of sql/queries/*/​*.sql, run EXPLAIN
ANALYZE on each one against the live database, and report real
measured execution times.

Why this exists: docs/sql_analysis/query_catalog.md claims a specific
execution time for all 30 queries. Those numbers need to come from
actually running the queries, not from guessing -- this script is
what generates them, and it's kept in the repo so the numbers are
reproducible by anyone who clones the project and has the database
loaded (Steps 4-5), not just asserted once and left unverifiable.

Each query file uses a consistent comment convention:
    -- -----...
    -- EXEC-01: <title>
    -- Business Question: ...
    -- -----...
    <SQL statement>

This script parses on that convention to extract individual runnable
statements.

Usage
-----
    python python/scripts/benchmark_queries.py
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from config.db_config import get_psycopg2_connection  # noqa: E402

PROJECT_ROOT = Path(__file__).resolve().parents[2]
QUERIES_DIR = PROJECT_ROOT / "sql" / "queries"

# Matches a query ID header comment, e.g. "-- EXEC-01: Company-wide ..."
QUERY_ID_PATTERN = re.compile(r"^--\s*([A-Z]+-\d+):\s*(.+)$")


def parse_queries_from_file(path: Path) -> list[tuple[str, str, str]]:
    """
    Returns a list of (query_id, title, sql_text) tuples parsed out of
    one query file, using the "-- ID: title" comment convention as a
    delimiter between queries.
    """
    lines = path.read_text().splitlines()
    queries = []
    current_id, current_title, current_sql_lines = None, None, []

    def flush():
        if current_id is not None:
            sql = "\n".join(current_sql_lines).strip()
            # Drop trailing comment-only lines and stray semicolons
            sql = sql.strip().rstrip(";").strip()
            if sql:
                queries.append((current_id, current_title, sql))

    for line in lines:
        match = QUERY_ID_PATTERN.match(line.strip())
        if match:
            flush()
            current_id, current_title = match.group(1), match.group(2)
            current_sql_lines = []
        elif current_id is not None:
            if line.strip().startswith("--"):
                continue  # skip explanatory comment lines
            current_sql_lines.append(line)
    flush()
    return queries


def benchmark_query(conn, sql: str) -> float:
    """Run EXPLAIN ANALYZE and extract the real 'Execution Time' in ms."""
    with conn.cursor() as cur:
        cur.execute(f"SET search_path TO globalmart; EXPLAIN ANALYZE {sql}")
        plan_lines = [row[0] for row in cur.fetchall()]
    for line in plan_lines:
        m = re.search(r"Execution Time:\s*([\d.]+)\s*ms", line)
        if m:
            return float(m.group(1))
    raise ValueError("Execution Time not found in EXPLAIN ANALYZE output")


def main() -> None:
    conn = get_psycopg2_connection()
    results = []
    try:
        for sql_file in sorted(QUERIES_DIR.glob("*/*.sql")):
            for query_id, title, sql in parse_queries_from_file(sql_file):
                try:
                    ms = benchmark_query(conn, sql)
                    conn.rollback()  # EXPLAIN ANALYZE runs read-only SELECTs; rollback is defensive
                    results.append((query_id, title, ms))
                    print(f"{query_id:<12} {ms:>8.2f} ms   {title}")
                except Exception as e:
                    conn.rollback()
                    print(f"{query_id:<12} FAILED: {e}")
    finally:
        conn.close()

    print(f"\nTotal queries benchmarked: {len(results)}")
    if results:
        avg_ms = sum(r[2] for r in results) / len(results)
        print(f"Average execution time: {avg_ms:.2f} ms")
        print(f"Slowest: {max(results, key=lambda r: r[2])}")
        print(f"Fastest: {min(results, key=lambda r: r[2])}")


if __name__ == "__main__":
    main()
