import json
import os
from typing import List, Dict, Any

HISTORY_FILE = os.path.join(os.path.dirname(__file__), "history.json")

def load_history() -> List[Dict[str, Any]]:
    if not os.path.exists(HISTORY_FILE):
        return []
    try:
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return []

def save_test_result(data: Dict[str, Any]) -> Dict[str, Any]:
    history = load_history()
    # Deduplicate by URL (keep most recent first)
    url = data.get("url")
    history = [item for item in history if item.get("url") != url]
    history.insert(0, data)
    
    # Keep last 50 items
    history = history[:50]
    
    try:
        with open(HISTORY_FILE, "w", encoding="utf-8") as f:
            json.dump(history, f, indent=2)
    except Exception as e:
        print(f"Error saving history to JSON: {e}")
        
    return data

def get_recent_history(limit: int = 15) -> List[Dict[str, Any]]:
    history = load_history()
    return history[:limit]
