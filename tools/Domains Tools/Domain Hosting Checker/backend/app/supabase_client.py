import time
from app.config import SUPABASE_URL, SUPABASE_KEY

# In-memory backup store for recent domain check logs
MEMORY_CHECK_LOGS = []

supabase_client = None

if SUPABASE_URL and SUPABASE_KEY:
    try:
        from supabase import create_client
        supabase_client = create_client(SUPABASE_URL, SUPABASE_KEY)
    except Exception as e:
        print(f"[Supabase Warning] Could not initialize Supabase Python client: {e}")

def save_domain_check(data: dict):
    """Saves domain check record to Supabase database table 'domain_checks' or memory store."""
    record = {
        "given_url": data.get("given_url"),
        "domain": data.get("domain"),
        "hosting": data.get("hosting"),
        "registrar": data.get("registrar"),
        "server_ip": data.get("server_ip"),
        "name_servers": data.get("name_servers"),
        "creation_date": data.get("creation_date"),
        "expiration_date": data.get("expiration_date"),
        "updation_date": data.get("updation_date"),
        "created_at": data.get("timestamp")
    }
    
    # Store in memory cache (latest 50)
    MEMORY_CHECK_LOGS.insert(0, record)
    if len(MEMORY_CHECK_LOGS) > 50:
        MEMORY_CHECK_LOGS.pop()

    if supabase_client:
        try:
            supabase_client.table("domain_checks").insert(record).execute()
        except Exception as err:
            print(f"[Supabase Sync Note] Insert to domain_checks table: {err}")

def get_recent_checks(limit: int = 15):
    """Fetches recent domain check records from Supabase or memory store."""
    if supabase_client:
        try:
            response = supabase_client.table("domain_checks").select("*").order("created_at", desc=True).limit(limit).execute()
            if response.data:
                return response.data
        except Exception:
            pass
            
    return MEMORY_CHECK_LOGS[:limit]
