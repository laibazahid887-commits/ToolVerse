import sqlite3
from pathlib import Path

db_path = Path(__file__).resolve().parent.parent / "database" / "app.db"
conn = sqlite3.connect(db_path)
conn.row_factory = sqlite3.Row
cursor = conn.cursor()

tables = [r[0] for r in cursor.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()]

print("=" * 60)
print("DEEP AUDIT OF ALL DATABASE TABLES AND RECORDS")
print("=" * 60)

for t in tables:
    if t == 'sqlite_sequence': continue
    rows = cursor.execute(f"SELECT * FROM {t}").fetchall()
    print(f"\nTABLE: [{t}] ({len(rows)} records)")
    for idx, r in enumerate(rows[:5]):
        print(f"  #{idx+1}: {dict(r)}")
    if len(rows) > 5:
        print(f"  ... and {len(rows)-5} more records")
