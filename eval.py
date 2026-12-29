import json
import sqlite3
import statistics
import time
from pathlib import Path

DB_PATH = Path("ecommerce.db")
QUERY_PATH = Path("target.sql")
GOLDEN_PATH = Path("golden.json")
RUNS = 5


def run_query(conn: sqlite3.Connection, sql: str) -> tuple[list[tuple], list[str], float]:
    times_ms: list[float] = []
    rows: list[tuple] = []
    columns: list[str] = []

    for _ in range(RUNS):
        start = time.perf_counter()
        cursor = conn.execute(sql)
        rows = cursor.fetchall()
        elapsed_ms = (time.perf_counter() - start) * 1000
        times_ms.append(elapsed_ms)
        if not columns and cursor.description:
            columns = [desc[0] for desc in cursor.description]

    median_ms = round(statistics.median(times_ms), 2)
    return rows, columns, median_ms


def main() -> None:
    if not DB_PATH.exists():
        raise FileNotFoundError(f"Missing {DB_PATH}. Run 'python setup_db.py' first.")

    sql = QUERY_PATH.read_text(encoding="utf-8")

    with sqlite3.connect(DB_PATH) as conn:
        rows, columns, median_ms = run_query(conn, sql)

    result = [dict(zip(columns, row)) for row in rows]

    if not GOLDEN_PATH.exists():
        GOLDEN_PATH.write_text(json.dumps(result, indent=2), encoding="utf-8")
        print(f"Created {GOLDEN_PATH} ({len(result)} rows)")
        print(f"Baseline median latency ({RUNS} runs): {median_ms:.2f} ms")
        return

    golden = json.loads(GOLDEN_PATH.read_text(encoding="utf-8"))
    if result == golden:
        print(f"PASS — Output matches {GOLDEN_PATH} ({len(result)} rows)")
        print(f"Median latency ({RUNS} runs): {median_ms:.2f} ms")
    else:
        print(f"FAIL — Output differs from {GOLDEN_PATH}!")
        print(f"Expected {len(golden)} rows, got {len(result)} rows.")
        raise SystemExit(1)


if __name__ == "__main__":
    main()