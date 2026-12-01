# PTCL Speed Test - Enterprise Website Mgmt Tool

A modern, high-converting real-time **PTCL Speed Test** broadband bandwidth, latency, jitter, download, and upload diagnostic application built following the **Tier C Universal 5-Block Component Architecture**.

## Architecture & Folder Structure

```text
Ptcl Speed Test/
├── frontend/
│   ├── index.html              # Tier C 5-Block Workspace Page
│   ├── css/
│   │   └── style.css           # Slate Ice (#F8FAFC), Glassmorphism, Indigo/Violet Theme
│   └── js/
│       ├── app.js              # Canvas Gauge Renderer & UI Controller
│       ├── speed-engine.js     # Latency, Jitter, Download & Upload Test Routines
│       └── supabase-client.js  # Supabase Real-Time Broadcast & History Sync
├── backend/
│   ├── app.py                  # Python Backend API (Latency Ping, Download, Upload & IP Info)
│   ├── requirements.txt        # Python Dependencies
│   └── .env.example            # Supabase API Credentials Configuration
└── README.md
```

## Running the Application

### 1. Launch Python Backend
```bash
cd backend
pip install -r requirements.txt
python app.py
```
The API server will run on `http://localhost:5000`.

### 2. Launch Frontend
You can open `frontend/index.html` directly in any standard browser or serve it using any HTTP local server (e.g. `npx serve frontend` or `python -m http.server 8080 --directory frontend`).

## Supabase Real-Time Database Setup (Optional)
To enable cloud database persistence and live multi-client broadcast:
1. Create a table named `speed_tests` in your Supabase project with columns:
   - `id` (uuid or text)
   - `timestamp` (timestamptz)
   - `server` (text)
   - `download_mbps` (numeric)
   - `upload_mbps` (numeric)
   - `ping_ms` (numeric)
   - `jitter_ms` (numeric)
   - `isp` (text)
   - `ip` (text)
   - `location` (text)
   - `score` (integer)
2. Set `SUPABASE_URL` and `SUPABASE_ANON_KEY` in `backend/.env`.
3. Pass config to window `SUPABASE_CONFIG` in `frontend/js/supabase-client.js`.
