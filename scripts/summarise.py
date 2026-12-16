#!/usr/bin/env python3
"""Summarise a dbt build into results.json.

Reads target/run_results.json (written by `dbt build`) and queries the DuckDB
warehouse for row counts. Run after `dbt build`:

    python3 scripts/summarise.py
"""
from __future__ import annotations

import json
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parent.parent
RUN_RESULTS = ROOT / "target" / "run_results.json"
WAREHOUSE = ROOT / "warehouse.duckdb"
OUT = ROOT / "results.json"

MARTS = [
    "mart_solver_leaderboard",
    "mart_daily_volume",
    "mart_settlement_cost",
    "mart_anomalies",
    "mart_market_concentration",
]


def _find_table(con: duckdb.DuckDBPyConnection, name: str) -> str | None:
    row = con.execute(
        "select table_schema from information_schema.tables where table_name = ?",
        [name],
    ).fetchone()
    return f"{row[0]}.{name}" if row else None


def main() -> int:
    if not RUN_RESULTS.exists():
        raise SystemExit("target/run_results.json not found — run `dbt build` first")

    rr = json.loads(RUN_RESULTS.read_text())
    results = rr.get("results", [])

    models = [r for r in results if r["unique_id"].startswith("model.")]
    tests = [r for r in results if r["unique_id"].startswith("test.")]
    seeds = [r for r in results if r["unique_id"].startswith("seed.")]
    tests_passed = sum(1 for t in tests if t["status"] == "pass")
    tests_failed = sum(1 for t in tests if t["status"] not in ("pass", "skipped"))

    con = duckdb.connect(str(WAREHOUSE), read_only=True)
    counts: dict[str, int] = {}
    for m in MARTS:
        t = _find_table(con, m)
        if t:
            counts[m] = con.execute(f"select count(*) from {t}").fetchone()[0]

    settlements_tbl = _find_table(con, "raw_settlements")
    settlements = (
        con.execute(f"select count(*) from {settlements_tbl}").fetchone()[0]
        if settlements_tbl
        else 0
    )

    anomalies = counts.get("mart_anomalies", 0)
    concentration = {}
    t = _find_table(con, "mart_market_concentration")
    if t:
        row = con.execute(f"select n_solvers, hhi, top1_share from {t}").fetchone()
        concentration = {"n_solvers": row[0], "hhi": row[1], "top1_share": row[2]}

    out = {
        "dbt": {
            "models_built": len(models),
            "models_passed": sum(1 for m in models if m["status"] == "success"),
            "seeds_loaded": len(seeds),
            "tests_total": len(tests),
            "tests_passed": tests_passed,
            "tests_failed": tests_failed,
        },
        "rows": {
            "settlements_modeled": settlements,
            **{k: v for k, v in counts.items()},
        },
        "anomalies_reported": anomalies,
        "market_concentration": concentration,
    }
    OUT.write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
