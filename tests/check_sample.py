"""Independent fixture check using SQLite. Does not execute Spark."""
import csv
import sqlite3
from pathlib import Path

root = Path(__file__).resolve().parents[1]
with (root / "sample/candidates.csv").open(encoding="utf-8") as source:
    rows = list(csv.reader(source, delimiter=";"))[1:]
assert len(rows) == 7
db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE scores (coding REAL, interview REAL)")
db.executemany("INSERT INTO scores VALUES (?, ?)",
               [(r[-2] or None, r[-1] or None) for r in set(map(tuple, rows))])
result = db.execute("""
WITH flags AS (
    SELECT CASE WHEN coding IS NULL OR interview IS NULL THEN NULL
                WHEN coding >= 7 AND interview >= 7 THEN 1 ELSE 0 END AS hired
    FROM scores
)
SELECT COUNT(*), SUM(hired), SUM(hired=0), SUM(hired IS NULL), 100*AVG(hired)
FROM flags
""").fetchone()
assert result == (6, 3, 2, 1, 60.0), result
print("Fixture passed", result)
