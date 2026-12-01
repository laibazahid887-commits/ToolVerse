# Domain Age Checker - Universal Blueprint Tool

An enterprise-grade, high-performing **Domain Age Checker** web application built with HTML5, CSS3, JS, Python, and Supabase integration.

## Features
- **10-URL Bulk Lookup**: Input up to 10 domain URLs at once and receive instant comparative table results.
- **Precision Metrics**: Exact domain age calculated in Years, Months, and Days, plus Creation Date, Expiration Date, Registrar, and Trust/Health Ratings.
- **Glassmorphism Design**: Soft Slate Ice (`#F8FAFC`) with ambient radial blurs, vibrant indigo/violet accents, and sticky glass header matching Tier C Blueprint specs.
- **Supabase Real-Time Integration**: Live check feed broadcasting across sessions.
- **CSV & Clipboard Export**: Download full audit reports in CSV format or copy results with one click.
- **No Programming Language Names**: Zero programming language names displayed on the frontend interface.

## Project Structure
```text
Domain Age Checker/
├── frontend/
│   ├── index.html              # Main Tier C 5-Block Tool Page
│   ├── css/
│   │   └── style.css           # Glassmorphism Design System
│   └── js/
│       ├── app.js              # Application Logic
│       └── supabaseClient.js   # Supabase Client & Real-time setup
├── backend/
│   ├── main.py                 # FastAPI Application Server
│   ├── whois_service.py        # Domain WHOIS & RDAP Lookup Service
│   ├── supabase_service.py     # Supabase Backend Service
│   ├── schema.sql              # Supabase Database & Realtime Setup SQL
│   ├── requirements.txt        # Backend dependencies
│   └── .env.example            # Environment setup
└── README.md                   # Project Documentation
```

## Setup & Running Locally

### 1. Install Backend Dependencies
Navigate to the `backend/` directory and install the required Python packages:
```bash
cd backend
pip install -r requirements.txt
```

### 2. Configure Supabase (Optional)
Copy `.env.example` to `.env` in `backend/` and set your Supabase credentials:
```bash
SUPABASE_URL=https://your-supabase-url.supabase.co
SUPABASE_KEY=your-supabase-anon-key
```
Execute `backend/schema.sql` in your Supabase SQL Editor to enable the `domain_checks` table and Realtime stream.

### 3. Start the Backend API Server
Run the backend server:
```bash
python -m uvicorn main:app --host 127.0.0.1 --port 8000 --reload
```

### 4. Launch Frontend
Open `frontend/index.html` in your web browser, or serve it using any HTTP server.
