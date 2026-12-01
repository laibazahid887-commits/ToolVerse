import os
import time
import random
from dotenv import load_dotenv

load_dotenv()

supabase_url = os.getenv('SUPABASE_URL', '')
supabase_key = os.getenv('SUPABASE_ANON_KEY', '')

is_configured = bool(supabase_url and supabase_key and 'your-supabase-project' not in supabase_url)

supabase = None
if is_configured:
    try:
        from supabase import create_client
        supabase = create_client(supabase_url, supabase_key)
    except Exception as err:
        print(f"[Supabase Notice]: Client initialization notice ({err})")

# In-memory fallback list
in_memory_history = []

def save_test_result(data):
    record = {
        'id': data.get('id') or f"speed_{int(time.time()*1000)}_{random.randint(100,999)}",
        'url': data.get('url'),
        'domain': data.get('domain'),
        'strategy': data.get('strategy', 'desktop'),
        'performance_score': data.get('performanceScore'),
        'core_web_vitals': data.get('coreWebVitals'),
        'timing_metrics': data.get('timingMetrics'),
        'page_stats': data.get('pageStats'),
        'detailed_tables': data.get('detailedTables'),
        'opportunities': data.get('opportunities', []),
        'diagnostics': data.get('diagnostics', []),
        'created_at': data.get('testedAt') or time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())
    }

    # Store in memory fallback
    in_memory_history.insert(0, record)
    if len(in_memory_history) > 50:
        in_memory_history.pop()

    if supabase:
        try:
            res = supabase.table('speed_tests').insert([record]).execute()
            if res.data and len(res.data) > 0:
                return res.data[0]
        except Exception as e:
            print(f"[Supabase Notice]: Insert notice, using local memory ({e})")

    return record

def get_recent_history(limit=10):
    if supabase:
        try:
            res = supabase.table('speed_tests').select('*').order('created_at', desc=True).limit(limit).execute()
            if res.data and len(res.data) > 0:
                return res.data
        except Exception as e:
            print(f"[Supabase Notice]: History fetch notice ({e})")

    return in_memory_history[:limit]

def get_test_by_id(test_id):
    if supabase:
        try:
            res = supabase.table('speed_tests').select('*').eq('id', test_id).execute()
            if res.data and len(res.data) > 0:
                return res.data[0]
        except Exception as e:
            print(f"[Supabase Notice]: GetById fetch notice ({e})")

    for item in in_memory_history:
        if item.get('id') == test_id:
            return item
    return None
