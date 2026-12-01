import os
import logging
from dotenv import load_dotenv

load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL", "")
SUPABASE_KEY = os.getenv("SUPABASE_KEY", "")

supabase_client = None

if SUPABASE_URL and SUPABASE_KEY and SUPABASE_URL != "https://your-supabase-url.supabase.co":
    try:
        from supabase import create_client
        supabase_client = create_client(SUPABASE_URL, SUPABASE_KEY)
        logging.info("Supabase client initialized successfully.")
    except Exception as e:
        logging.warning(f"Failed to initialize Supabase client: {e}")

def save_domain_check(data: dict):
    """Save domain check log entry into Supabase domain_checks table."""
    if not supabase_client:
        return None

    try:
        payload = {
            "domain": data.get("domain"),
            "creation_date": data.get("creation_date"),
            "expiration_date": data.get("expiration_date"),
            "age_string": data.get("age_string"),
            "total_days": data.get("total_days", 0),
            "registrar": data.get("registrar")
        }
        res = supabase_client.table("domain_checks").insert(payload).execute()
        return res
    except Exception as e:
        logging.error(f"Error saving to Supabase: {e}")
        return None

def get_recent_checks(limit: int = 10):
    """Retrieve recent domain checks from Supabase."""
    if not supabase_client:
        return []

    try:
        res = supabase_client.table("domain_checks").select("*").order("created_at", desc=True).limit(limit).execute()
        return res.data if res.data else []
    except Exception as e:
        logging.error(f"Error fetching from Supabase: {e}")
        return []
