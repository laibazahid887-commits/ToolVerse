import os
import json
import random
import string
from datetime import datetime, timedelta, timezone
from typing import Optional, Dict, Any, List

from fastapi import FastAPI, Request, HTTPException
from starlette.background import BackgroundTask
from fastapi.responses import HTMLResponse, RedirectResponse, JSONResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, HttpUrl

app = FastAPI(title="URL Shortener API", version="2.0.0")

# CORS setup
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DATA_FILE = os.path.join(os.path.dirname(__file__), "store.json")

def load_store() -> Dict[str, Any]:
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                return {"urls": data.get("urls", {}), "clicks": data.get("clicks", [])}
        except Exception as e:
            print(f"Error loading store.json: {e}")
    return {"urls": {}, "clicks": []}

def save_store(store: Dict[str, Any]):
    try:
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(store, f, indent=2, ensure_ascii=False)
    except Exception as e:
        print(f"Error saving store.json: {e}")

def purge_expired_urls(store: Dict[str, Any]) -> bool:
    now = datetime.now(timezone.utc)
    urls = store.get("urls", {})
    to_delete = []
    
    for code, record in urls.items():
        exp_str = record.get("expires_at")
        if exp_str:
            try:
                # Handle ISO timestamps ending with Z or offset
                exp_dt = datetime.fromisoformat(exp_str.replace("Z", "+00:00"))
                if exp_dt < now:
                    to_delete.append(code)
            except Exception:
                pass
                
    if to_delete:
        for code in to_delete:
            del store["urls"][code]
        return True
    return False

def generate_short_code(length: int = 6) -> str:
    chars = string.ascii_letters + string.digits
    return ''.join(random.choice(chars) for _ in range(length))

def normalize_url(url_str: str) -> str:
    url_str = url_str.strip()
    if not url_str.startswith("http://") and not url_str.startswith("https://"):
        url_str = "https://" + url_str
    return url_str

class ShortenRequest(BaseModel):
    originalUrl: Optional[str] = None
    url: Optional[str] = None

@app.get("/api/health")
def health_check():
    return {
        "status": "ok",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "service": "Python FastAPI URL Shortener"
    }

@app.post("/api/shorten")
def shorten_url(body: ShortenRequest, request: Request):
    raw_url = (body.originalUrl or body.url or "").strip()
    if not raw_url:
        raise HTTPException(status_code=400, detail="Valid originalUrl or url string is required")
        
    clean_url = normalize_url(raw_url)
    
    store = load_store()
    purge_expired_urls(store)
    
    # Generate unique 6-char code
    short_code = generate_short_code()
    attempts = 0
    while short_code in store["urls"] and attempts < 10:
        short_code = generate_short_code()
        attempts += 1
        
    now_utc = datetime.now(timezone.utc)
    expires_at = (now_utc + timedelta(days=7)).isoformat()
    
    # Simple title extraction
    title = clean_url.replace("https://", "").replace("http://", "").split("/")[0]
    
    record = {
        "id": f"url-{int(now_utc.timestamp() * 1000)}-{generate_short_code(5).lower()}",
        "original_url": clean_url,
        "short_code": short_code,
        "custom_alias": None,
        "title": title,
        "click_count": 0,
        "expires_at": expires_at,
        "is_active": True,
        "created_at": now_utc.isoformat()
    }
    
    store["urls"][short_code] = record
    save_store(store)
    
    host = request.headers.get("host", "localhost:5005")
    scheme = "https" if request.url.scheme == "https" else "http"
    short_url = f"{scheme}://{host}/s/{short_code}"
    
    response_data = dict(record)
    response_data["shortUrl"] = short_url
    response_data["displayUrl"] = short_url
    response_data["redirectUrl"] = short_url
    
    return {"success": True, "data": response_data}

@app.get("/api/urls")
def get_urls(request: Request):
    store = load_store()
    purge_expired_urls(store)
    
    host = request.headers.get("host", "localhost:5005")
    scheme = "https" if request.url.scheme == "https" else "http"
    
    urls_list = list(store.get("urls", {}).values())
    # Sort descending by created_at
    urls_list.sort(key=lambda x: x.get("created_at", ""), reverse=True)
    
    formatted = []
    for u in urls_list[:20]:
        item = dict(u)
        item["shortUrl"] = f"{scheme}://{host}/s/{u['short_code']}"
        formatted.append(item)
        
    return {"success": True, "data": formatted}

@app.get("/api/stats/{code}")
def get_stats(code: str, request: Request):
    store = load_store()
    purge_expired_urls(store)
    
    urls = store.get("urls", {})
    record = urls.get(code)
    
    if not record:
        # Search by custom alias if any
        for r in urls.values():
            if r.get("custom_alias") == code:
                record = r
                break
                
    if not record:
        raise HTTPException(status_code=404, detail="Short link not found")
        
    clicks = [c for c in store.get("clicks", []) if c.get("short_code") == code or c.get("url_id") == record.get("id")]
    
    host = request.headers.get("host", "localhost:5005")
    scheme = "https" if request.url.scheme == "https" else "http"
    item = dict(record)
    item["shortUrl"] = f"{scheme}://{host}/s/{record['short_code']}"
    
    return {"success": True, "data": {"url": item, "clicks": clicks[:50]}}

def log_click_async(code: str, user_agent: str, ip: str, referer: str):
    store = load_store()
    urls = store.get("urls", {})
    record = urls.get(code)
    if not record:
        for r in urls.values():
            if r.get("custom_alias") == code:
                record = r
                break
    if record:
        record["click_count"] = record.get("click_count", 0) + 1
        
        now_utc = datetime.now(timezone.utc)
        click_entry = {
            "id": f"click-{int(now_utc.timestamp() * 1000)}-{generate_short_code(5).lower()}",
            "url_id": record.get("id"),
            "short_code": record.get("short_code"),
            "clicked_at": now_utc.isoformat(),
            "user_agent": user_agent or "Unknown Browser",
            "ip_address": ip or "127.0.0.1",
            "referer": referer or "Direct",
            "country": "United States"
        }
        
        clicks = store.get("clicks", [])
        clicks.insert(0, click_entry)
        store["clicks"] = clicks[:100]  # Keep last 100
        save_store(store)

@app.get("/s/{code}")
def redirect_short_url(code: str, request: Request):
    store = load_store()
    purge_expired_urls(store)
    
    urls = store.get("urls", {})
    record = urls.get(code)
    
    if not record:
        for r in urls.values():
            if r.get("custom_alias") == code:
                record = r
                break
                
    if not record:
        return HTMLResponse(status_code=404, content=f"""
            <!DOCTYPE html>
            <html>
            <head>
              <title>404 - Short Link Not Found</title>
              <style>
                body {{ font-family: system-ui, sans-serif; background: #0f172a; color: #f8fafc; display: flex; align-items: center; justify-content: center; height: 100vh; margin: 0; }}
                .card {{ background: rgba(255,255,255,0.05); padding: 2.5rem; border-radius: 1rem; border: 1px solid rgba(255,255,255,0.1); text-align: center; max-width: 420px; }}
                h1 {{ color: #f43f5e; margin-top: 0; }}
                a {{ color: #6366f1; text-decoration: none; font-weight: 600; }}
              </style>
            </head>
            <body>
              <div class="card">
                <h1>404 Not Found</h1>
                <p>The shortened link <code>/s/{code}</code> does not exist or has expired.</p>
                <br/>
                <a href="/">← Back to URL Shortener</a>
              </div>
            </body>
            </html>
        """)
        
    exp_str = record.get("expires_at")
    if exp_str:
        try:
            exp_dt = datetime.fromisoformat(exp_str.replace("Z", "+00:00"))
            if exp_dt < datetime.now(timezone.utc):
                return HTMLResponse(status_code=410, content="""
                    <!DOCTYPE html>
                    <html>
                    <head><title>Link Expired</title></head>
                    <body style="font-family:sans-serif; background:#0f172a; color:#fff; text-align:center; padding:50px;">
                      <h2>Link Expired</h2>
                      <p>This short URL has reached its expiration date.</p>
                      <br/>
                      <a href="/" style="color:#6366f1;">← Back to URL Shortener</a>
                    </body>
                    </html>
                """)
        except Exception:
            pass

    user_agent = request.headers.get("user-agent", "Unknown")
    referer = request.headers.get("referer", "Direct")
    ip = request.headers.get("x-forwarded-for") or (request.client.host if request.client else "127.0.0.1")
    
    bg_task = BackgroundTask(log_click_async, code, user_agent, ip, referer)
    
    return RedirectResponse(url=record["original_url"], status_code=307, background=bg_task)

# Serve Frontend static assets and index.html
FRONTEND_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "frontend"))

if os.path.exists(FRONTEND_DIR):
    app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")

@app.get("/")
def read_root():
    index_file = os.path.join(FRONTEND_DIR, "index.html")
    if os.path.exists(index_file):
        return FileResponse(index_file)
    return {"message": "URL Shortener API running cleanly in Python FastAPI"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=5005, reload=True)
