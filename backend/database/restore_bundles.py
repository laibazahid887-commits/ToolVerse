import sqlite3
import shutil
import datetime
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "app.db"
BACKUP_SOURCE = BASE_DIR / "backups" / "backup_20260916_182039.db"

# 1. Safety backup
timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
safety_file = BASE_DIR / "backups" / f"pre_bundle_restore_{timestamp}.db"
shutil.copyfile(DB_PATH, safety_file)
print(f"[+] Created safety backup at {safety_file.name}")

# 2. Extract original bundles
src = sqlite3.connect(BACKUP_SOURCE)
src.row_factory = sqlite3.Row
src_cur = src.cursor()
src_cur.execute("SELECT * FROM tool_bundles WHERE id IN (1, 2, 3, 4)")
bundles = [dict(r) for r in src_cur.fetchall()]

src_cur.execute("SELECT * FROM bundle_tools WHERE bundle_id IN (1, 2, 3, 4)")
bundle_tools = [dict(r) for r in src_cur.fetchall()]
src.close()

# 3. Insert into active app.db
dst = sqlite3.connect(DB_PATH)
dst_cur = dst.cursor()

# Remove test residue
dst_cur.execute("DELETE FROM tool_bundles WHERE slug LIKE '%test%' OR id = 7")
dst_cur.execute("DELETE FROM bundle_tools WHERE bundle_id NOT IN (1, 2, 3, 4)")

for b in bundles:
    dst_cur.execute("""
        INSERT OR REPLACE INTO tool_bundles (
            id, slug, name, description, icon, color_theme,
            price_monthly, price_yearly, discount_badge,
            daily_limit, features, is_active, is_featured, created_at, updated_at
        ) VALUES (
            :id, :slug, :name, :description, :icon, :color_theme,
            :price_monthly, :price_yearly, :discount_badge,
            :daily_limit, :features, :is_active, :is_featured, :created_at, :updated_at
        )
    """, b)

for bt in bundle_tools:
    dst_cur.execute("""
        INSERT OR IGNORE INTO bundle_tools (id, bundle_id, tool_id, created_at)
        VALUES (:id, :bundle_id, :tool_id, :created_at)
    """, bt)

dst.commit()

dst_cur.execute("SELECT COUNT(*) FROM tool_bundles")
bundles_count = dst_cur.fetchone()[0]
dst_cur.execute("SELECT COUNT(*) FROM bundle_tools")
bundle_tools_count = dst_cur.fetchone()[0]

print(f"[+] Restored bundles: {bundles_count}")
print(f"[+] Restored bundle-tool mappings: {bundle_tools_count}")
dst.close()
