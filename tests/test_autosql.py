import json
import sqlite3
from pathlib import Path

DB_PATH = Path("ecommerce.db")
QUERY_PATH = Path("target.sql")
GOLDEN_PATH = Path("golden.json")


def test_target_query_matches_golden() -> None:
    sql = QUERY_PATH.read_text(encoding="utf-8")
    golden = json.loads(GOLDEN_PATH.read_text(encoding="utf-8"))

    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.execute(sql)
        columns = [desc[0] for desc in cursor.description]
        result = [dict(zip(columns, row)) for row in cursor.fetchall()]

    assert result == golden