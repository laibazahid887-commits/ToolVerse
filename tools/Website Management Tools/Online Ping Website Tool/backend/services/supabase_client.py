import os
import time
import random
from datetime import datetime, timezone
from dotenv import load_dotenv

load_dotenv()

supabase_url = os.getenv("SUPABASE_URL") or os.getenv("NEXT_PUBLIC_SUPABASE_URL")
supabase_key = os.getenv("SUPABASE_ANON_KEY") or os.getenv("NEXT_PUBLIC_SUPABASE_ANON_KEY")

supabase = None
in_memory_history = []

if supabase_url and supabase_key and supabase_url != "your_supabase_project_url":
    try:
        from supabase import create_client
        supabase = create_client(supabase_url, supabase_key)
        print("[Supabase] Initialized successfully.")
    except Exception as err:
        print(f"[Supabase] Failed to initialize Supabase client: {err}")
else:
    print("[Supabase] No credentials found. Running with in-memory store.")

def save_ping_record(ping_data):
    rand_id = f"ping_{int(time.time() * 1000)}_{hex(random.randint(10000, 99999))[2:]}"
    record = {
        "id": rand_id,
        "url": ping_data.get("url"),
        "domain": ping_data.get("domain"),
        "protocol": ping_data.get("protocol", "https"),
        "status": ping_data.get("status", "Online"),
        "status_code": ping_data.get("statusCode", 200),
        "avg_latency": ping_data.get("avgLatency"),
        "min_latency": ping_data.get("minLatency"),
        "max_latency": ping_data.get("maxLatency"),
        "jitter": ping_data.get("jitter"),
        "packet_loss": ping_data.get("packetLoss"),
        "ip_address": ping_data.get("ipAddress"),
        "dns_time": ping_data.get("dnsTime"),
        "ping_data": ping_data,
        "created_at": datetime.now(timezone.utc).isoformat()
    }

    if supabase:
        try:
            res = supabase.table("ping_audits").insert(record).execute()
            if res and res.data:
                return res.data[0]
            in_memory_history.insert(0, record)
            return record
        except Exception as err:
            print(f"[Supabase Insert Exception]: {err}")
            in_memory_history.insert(0, record)
            return record
    else:
        in_memory_history.insert(0, record)
        if len(in_memory_history) > 50:
            in_memory_history.pop()
        return record

def get_ping_history(limit=20):
    if supabase:
        try:
            res = supabase.table("ping_audits").select("*").order("created_at", desc=True).limit(limit).execute()
            if res and res.data:
                return res.data
        except Exception as err:
            print(f"[Supabase Fetch Exception]: {err}")
            return in_memory_history[:limit]
    return in_memory_history[:limit]
