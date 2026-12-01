import sqlite3
from pathlib import Path

db_path = Path(__file__).resolve().parent.parent / "database" / "app.db"
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

print("--- PURGING REMAINING DUMMY DATABASE RECORDS ---")

# 1. Delete dummy demo API key
cursor.execute("DELETE FROM api_keys WHERE client_name = 'Demo Client Corp' OR key_prefix LIKE '%live_dd2b%'")
print(" [+] Removed dummy Demo Client API key.")

# 2. Delete dummy user subscriptions
cursor.execute("DELETE FROM user_subscriptions WHERE user_id NOT IN (SELECT id FROM users)")
print(" [+] Purged orphan/dummy user subscriptions.")

# 3. Delete dummy test blog posts (ID 49 and 65 which had '<p>Article content test</p>')
cursor.execute("DELETE FROM blog_posts WHERE content LIKE '%Article content test%' OR content LIKE '%Testing content creation%'")
print(" [+] Purged dummy test blog posts.")

# 4. Clean any orphan user_tool_usage
cursor.execute("DELETE FROM user_tool_usage WHERE user_id NOT IN (SELECT id FROM users)")
print(" [+] Cleaned orphan tool usage records.")

conn.commit()
conn.close()

print("--- PURGE COMPLETED SUCCESSFULLY ---")
