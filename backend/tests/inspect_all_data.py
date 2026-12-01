import sqlite3
from pathlib import Path

db_path = Path(__file__).resolve().parent.parent / "database" / "app.db"
conn = sqlite3.connect(db_path)
conn.row_factory = sqlite3.Row
cursor = conn.cursor()

tables = [r[0] for r in cursor.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()]
print("DATABASE TABLES & COUNTS:")
for t in tables:
    if t != 'sqlite_sequence':
        cnt = cursor.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
        print(f" - {t}: {cnt} rows")

print("\n--- SAMPLE USERS ---")
for u in cursor.execute("SELECT id, name, email, role, plan, status FROM users").fetchall():
    print(dict(u))

print("\n--- SAMPLE TASKS ---")
for tk in cursor.execute("SELECT id, title, assigned_to, priority, status FROM tasks").fetchall():
    print(dict(tk))

print("\n--- SAMPLE BLOG POSTS ---")
for b in cursor.execute("SELECT id, title, slug, category, status FROM blog_posts").fetchall():
    print(dict(b))

print("\n--- SAMPLE CATEGORIES ---")
for c in cursor.execute("SELECT id, name, slug, show_in_nav FROM categories").fetchall():
    print(dict(c))

print("\n--- SAMPLE MENUS ---")
for m in cursor.execute("SELECT id, title, url, placement, sort_order FROM menus").fetchall():
    print(dict(m))

print("\n--- SAMPLE SITEMAP CUSTOM ---")
for s in cursor.execute("SELECT id, url, title FROM sitemap_custom").fetchall():
    print(dict(s))

print("\n--- SAMPLE CODE SNIPPETS ---")
for cs in cursor.execute("SELECT id, name, placement FROM code_snippets").fetchall():
    print(dict(cs))

print("\n--- SAMPLE REDIRECTS ---")
for r in cursor.execute("SELECT id, source_path, target_path FROM redirects").fetchall():
    print(dict(r))

print("\n--- SAMPLE MEDIA ---")
for md in cursor.execute("SELECT id, filename, folder FROM media").fetchall():
    print(dict(md))
