import os
import time
import uuid
import requests
from dotenv import load_dotenv

load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL") or os.getenv("NEXT_PUBLIC_SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_ANON_KEY") or os.getenv("NEXT_PUBLIC_SUPABASE_ANON_KEY")

in_memory_history = []

def save_audit_record(audit_data: dict):
    record = {
        "id": f"audit_{int(time.time())}_{uuid.uuid4().hex[:5]}",
        "url": audit_data.get("url", ""),
        "domain": audit_data.get("domain", ""),
        "score": audit_data.get("score", 0),
        "passed_count": audit_data.get("summary", {}).get("passed", 0),
        "warnings_count": audit_data.get("summary", {}).get("warnings", 0),
        "errors_count": audit_data.get("summary", {}).get("errors", 0),
        "audit_data": audit_data,
        "created_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    }

    if SUPABASE_URL and SUPABASE_KEY and SUPABASE_URL != "your_supabase_project_url":
        try:
            endpoint = f"{SUPABASE_URL.rstrip('/')}/rest/v1/seo_audits"
            headers = {
                "apikey": SUPABASE_KEY,
                "Authorization": f"Bearer {SUPABASE_KEY}",
                "Content-Type": "application/json",
                "Prefer": "return=representation"
            }
            res = requests.post(endpoint, json=record, headers=headers, timeout=5)
            if res.status_code in (200, 201):
                data = res.json()
                return data[0] if isinstance(data, list) and len(data) > 0 else record
            else:
                print(f"[Supabase Insert Warning] Status {res.status_code}: {res.text}")
                in_memory_history.insert(0, record)
                return record
        except Exception as e:
            print(f"[Supabase Exception] {e}")
            in_memory_history.insert(0, record)
            return record
    else:
        in_memory_history.insert(0, record)
        if len(in_memory_history) > 50:
            in_memory_history.pop()
        return record

def get_audit_history(limit: int = 20):
    if SUPABASE_URL and SUPABASE_KEY and SUPABASE_URL != "your_supabase_project_url":
        try:
            endpoint = f"{SUPABASE_URL.rstrip('/')}/rest/v1/seo_audits?select=*&order=created_at.desc&limit={limit}"
            headers = {
                "apikey": SUPABASE_KEY,
                "Authorization": f"Bearer {SUPABASE_KEY}"
            }
            res = requests.get(endpoint, headers=headers, timeout=5)
            if res.status_code == 200:
                return res.json()
            else:
                print(f"[Supabase Fetch Warning] Status {res.status_code}: {res.text}")
                return in_memory_history[:limit]
        except Exception as e:
            print(f"[Supabase Fetch Exception] {e}")
            return in_memory_history[:limit]
    return in_memory_history[:limit]
