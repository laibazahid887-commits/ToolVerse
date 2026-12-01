import sys, os
sys.path.insert(0, os.path.abspath("."))
import sqlite3
from app.services import categories_service, database_service

cats = categories_service.get_all()
tools = database_service.get_all_tools()

print("--- Current Categories & Exact Tool List ---")
for i, cat in enumerate(cats, 1):
    cname = cat['name']
    matched_tools = [t for t in tools if t['category'].lower().replace('_', ' ') == cname.lower().replace('_', ' ')]
    print(f"Row #{i}: {cname} ({len(matched_tools)} Tools)")
    for t in matched_tools:
        print(f"    - {t['name']}")
