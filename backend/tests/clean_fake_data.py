import sqlite3
from pathlib import Path

db_path = Path(__file__).resolve().parent.parent / "database" / "app.db"
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

print("--- CLEANING FAKE DATA FROM DATABASE ---")

# 1. Clean fake/test users (keep admin and core staff)
fake_emails = [
    'worker1@toolverse.com',
    'protester@toolverse.com',
    'hamza_test_worker@company.com',
    'marcus.vance@techcorp.io',
    'elena.design@studio.co',
    'david.m@clouddevs.net'
]
for email in fake_emails:
    cursor.execute("DELETE FROM users WHERE email = ?", (email,))
    print(f" [+] Removed fake user: {email}")

# 2. Clean fake tasks
cursor.execute("DELETE FROM tasks WHERE title LIKE '%Audit PDF Converter%' OR title LIKE '%Sync Verification Task%' OR title LIKE '%Test%'")
print(f" [+] Cleaned fake/duplicate tasks.")

# 3. Clean fake tool runs
cursor.execute("DELETE FROM tool_runs")
print(" [+] Reset fake tool_runs table.")

# 4. Clean duplicate/AI-test blog posts
cursor.execute("DELETE FROM blog_posts WHERE title LIKE '%Why High-Performance Avif Vs Webp%' OR title LIKE '%Audit Test%' OR title LIKE '%Test%'")
print(" [+] Cleaned test blog posts.")

# 5. Clean fake custom sitemap test URLs
cursor.execute("DELETE FROM custom_sitemap_urls WHERE url LIKE '%audit-seo-page%' OR url LIKE '%test%'")
print(" [+] Cleaned test sitemap URLs.")

# 6. Clean fake code injection snippets
cursor.execute("DELETE FROM code_injections WHERE name LIKE '%Audit Tracking Pixel%' OR name LIKE '%Test%'")
print(" [+] Cleaned test code injections.")

# 7. Clean fake redirect test rules
cursor.execute("DELETE FROM url_redirects WHERE source_path LIKE '%legacy-audit-source%' OR source_path LIKE '%test%'")
print(" [+] Cleaned test redirect rules.")

conn.commit()
conn.close()
print("\n--- DATABASE CLEANUP COMPLETED SUCCESSFULLY ---")
