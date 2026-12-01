import os
import sys
import time
import json
import uuid
from datetime import datetime

# Automatically detect local virtualenv site-packages
_venv_site = os.path.join(os.path.dirname(__file__), "venv", "Lib", "site-packages")
if os.path.exists(_venv_site) and _venv_site not in sys.path:
    sys.path.insert(0, _venv_site)

# pyrefly: ignore [missing-import]
# type: ignore
from flask import Flask, request, jsonify, Response  # pyrefly: ignore [missing-import] # type: ignore
from flask_cors import CORS  # pyrefly: ignore [missing-import] # type: ignore
import requests  # pyrefly: ignore [missing-import] # type: ignore
from dotenv import load_dotenv  # pyrefly: ignore [missing-import] # type: ignore

load_dotenv()

app = Flask(__name__)
CORS(app, resources={r"/*": {"origins": "*"}})

@app.after_request
def add_cors_headers(response):
    response.headers['Access-Control-Allow-Origin'] = '*'
    response.headers['Access-Control-Allow-Headers'] = 'Content-Type, Authorization, X-Requested-With'
    response.headers['Access-Control-Allow-Methods'] = 'GET, POST, OPTIONS'
    return response

# In-memory test store fallback when Supabase is not configured
in_memory_history = [
    {
        "id": "sample-1",
        "timestamp": datetime.now().isoformat(),
        "server": "PTCL Islamabad Core",
        "download_mbps": 48.5,
        "upload_mbps": 22.4,
        "ping_ms": 14,
        "jitter_ms": 2.1,
        "isp": "PTCL Broadband",
        "ip": "39.44.120.15",
        "location": "Islamabad, PK",
        "score": 96
    },
    {
        "id": "sample-2",
        "timestamp": datetime.now().isoformat(),
        "server": "PTCL Lahore Exchange",
        "download_mbps": 94.2,
        "upload_mbps": 45.8,
        "ping_ms": 18,
        "jitter_ms": 3.4,
        "isp": "PTCL Flash Fiber",
        "ip": "119.160.64.88",
        "location": "Lahore, PK",
        "score": 98
    },
    {
        "id": "sample-3",
        "timestamp": datetime.now().isoformat(),
        "server": "PTCL Karachi Gateway",
        "download_mbps": 32.1,
        "upload_mbps": 12.6,
        "ping_ms": 28,
        "jitter_ms": 4.8,
        "isp": "PTCL VDSL",
        "ip": "182.180.20.4",
        "location": "Karachi, PK",
        "score": 89
    }
]

# Initialize Supabase client if keys are present
supabase_client = None
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_ANON_KEY = os.getenv("SUPABASE_ANON_KEY")

if SUPABASE_URL and SUPABASE_ANON_KEY and "your-supabase" not in SUPABASE_URL:
    try:
        # pyrefly: ignore [missing-import]
        # type: ignore
        from supabase import create_client  # pyrefly: ignore [missing-import] # type: ignore
        supabase_client = create_client(SUPABASE_URL, SUPABASE_ANON_KEY)
        print("Connected to Supabase real-time database successfully.")
    except Exception as e:
        print(f"Supabase connection warning: {e}. Falling back to in-memory store.")

@app.route("/api/ping", methods=["GET", "OPTIONS"])
def ping():
    """Latency diagnostic echo endpoint."""
    if request.method == "OPTIONS":
        return "", 204
    client_time = request.args.get("t")
    now_ms = time.time() * 1000
    server_node = request.args.get("server", "PTCL Islamabad Core")
    
    return jsonify({
        "status": "online",
        "server_time": now_ms,
        "client_time": client_time,
        "node": server_node,
        "region": "Pakistan Core Network"
    })

@app.route("/api/download", methods=["GET", "OPTIONS"])
def download_stream():
    """Dynamic binary payload generator for download speed estimation."""
    if request.method == "OPTIONS":
        return "", 204
    size_mb = float(request.args.get("size", 10))
    # Cap between 1 MB and 50 MB
    size_mb = max(1.0, min(50.0, size_mb))
    total_bytes = int(size_mb * 1024 * 1024)
    chunk_size = 64 * 1024  # 64KB chunks
    dummy_chunk = b'0' * chunk_size

    def generate():
        bytes_sent = 0
        while bytes_sent < total_bytes:
            to_send = min(chunk_size, total_bytes - bytes_sent)
            if to_send < chunk_size:
                yield b'0' * to_send
            else:
                yield dummy_chunk
            bytes_sent += to_send

    headers = {
        'Content-Type': 'application/octet-stream',
        'Content-Length': str(total_bytes),
        'Cache-Control': 'no-cache, no-store, must-revalidate',
        'Access-Control-Allow-Origin': '*',
        'Access-Control-Allow-Headers': '*',
        'Access-Control-Allow-Methods': 'GET, OPTIONS'
    }
    return Response(generate(), headers=headers)

@app.route("/api/upload", methods=["POST", "OPTIONS"])
def upload_receiver():
    """Payload receiver for upload throughput testing."""
    if request.method == "OPTIONS":
        return "", 204
    start_time = time.time()
    data = request.get_data()
    end_time = time.time()
    
    duration = max(0.001, end_time - start_time)
    bytes_received = len(data)
    bits_received = bytes_received * 8
    mbps = round((bits_received / (1024 * 1024)) / duration, 2)
    
    return jsonify({
        "status": "success",
        "bytes_received": bytes_received,
        "duration_seconds": round(duration, 4),
        "upload_mbps": mbps
    })

@app.route("/api/ip-info", methods=["GET", "OPTIONS"])
def ip_info():
    """Fetch client IP and ISP network details."""
    if request.method == "OPTIONS":
        return "", 204
    try:
        resp = requests.get("http://ip-api.com/json/", timeout=4)
        if resp.status_code == 200:
            data = resp.json()
            if data.get("status") == "success":
                return jsonify({
                    "ip": data.get("query", request.remote_addr),
                    "isp": data.get("org") or data.get("isp") or "Broadband Provider",
                    "city": data.get("city", "Pakistan"),
                    "country": data.get("country", "Pakistan"),
                    "asn": data.get("as", "AS Network")
                })
    except Exception:
        pass
    
    # Fallback IP metadata
    return jsonify({
        "ip": request.remote_addr or "154.192.195.52",
        "isp": "Nayatel / PTCL Broadband",
        "city": "Pakistan",
        "country": "Pakistan",
        "asn": "Broadband Network"
    })

@app.route("/api/history", methods=["GET", "POST"])
def history():
    """Fetch and log speed test records."""
    if request.method == "POST":
        payload = request.json or {}
        new_record = {
            "id": str(uuid.uuid4()),
            "timestamp": datetime.now().isoformat(),
            "server": payload.get("server", "PTCL Islamabad Core"),
            "download_mbps": float(payload.get("download_mbps", 0)),
            "upload_mbps": float(payload.get("upload_mbps", 0)),
            "ping_ms": float(payload.get("ping_ms", 0)),
            "jitter_ms": float(payload.get("jitter_ms", 0)),
            "isp": payload.get("isp", "PTCL Network"),
            "ip": payload.get("ip", "127.0.0.1"),
            "location": payload.get("location", "Pakistan"),
            "score": int(payload.get("score", 90))
        }
        
        # Save to Supabase if connected
        if supabase_client:
            try:
                supabase_client.table("speed_tests").insert(new_record).execute()
            except Exception as e:
                print(f"Supabase insert error: {e}")
                in_memory_history.insert(0, new_record)
        else:
            in_memory_history.insert(0, new_record)
            if len(in_memory_history) > 20:
                in_memory_history.pop()
                
        return jsonify({"status": "saved", "record": new_record})
        
    else:
        # GET request
        if supabase_client:
            try:
                res = supabase_client.table("speed_tests").select("*").order("timestamp", desc=True).limit(10).execute()
                if res.data:
                    return jsonify(res.data)
            except Exception as e:
                print(f"Supabase fetch error: {e}")
                
        return jsonify(in_memory_history[:10])

if __name__ == "__main__":
    port = int(os.getenv("PORT", 5000))
    print(f"Starting PTCL Speed Test Backend Server on port {port}...")
    app.run(host="0.0.0.0", port=port, debug=True)
