import sqlite3
import json
from pathlib import Path

db_path = Path(__file__).resolve().parent.parent / "database" / "app.db"
conn = sqlite3.connect(db_path)
conn.row_factory = sqlite3.Row
cursor = conn.cursor()

tables = [r[0] for r in cursor.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()]

with open("backend/tests/db_dump_summary.txt", "w", encoding="utf-8") as out:
    for t in tables:
        if t == 'sqlite_sequence': continue
        rows = cursor.execute(f"SELECT * FROM {t}").fetchall()
        out.write(f"\nTABLE: [{t}] ({len(rows)} records)\n")
        for idx, r in enumerate(rows):
            out.write(f"  #{idx+1}: {json.dumps(dict(r), default=str)}\n")

print("Saved deep summary to backend/tests/db_dump_summary.txt")
