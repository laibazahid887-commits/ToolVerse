# Real-Time Domain Hosting Checker

A modern, high-performance, real-time web application for performing domain WHOIS, server IP, DNS A record, and hosting provider (ASN) audits. Built using **HTML5, CSS3, JavaScript, Python FastAPI, and Supabase Real-Time Client**, adhering to the **Universal Tier C 5-Block Architecture**.

---

## 🌟 Key Features

1. **Exact Result Table Match**: Formatted layout displaying:
   - Given URL
   - Domain
   - Hosting (ASN & Provider Name, e.g. `AS47583 Hostinger International Limited`)
   - Registrar
   - Server IP
   - Name Servers
   - Creation Date
   - Expiration Date
   - Updation Date
2. **Supabase Real-Time Sync**: Synchronizes domain lookup activity live across all connected browser tabs and clients.
3. **Glassmorphism Design System**: Premium Soft Slate Ice theme (`#F8FAFC`), Electric Indigo to Royal Violet accents, micro-animations, Ctrl+K search modal, and responsive dark/light mode toggle.
4. **No Frontend Technical Language Names**: Frontend copy and trust badges strictly avoid displaying programming language names.
5. **Python FastAPI Backend**: Live DNS resolution (`dnspython`), WHOIS (`python-whois` / RDAP fallback), and IP ASN lookup.
6. **Admin Dashboard**: Located at `frontend/admin/index.html` for monitoring query logs and live statistics.

---

## 📁 Project Architecture

```
Domain Hosting Checker/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py              # FastAPI Web API Server
│   │   ├── domain_checker.py    # WHOIS, DNS & IP ASN Lookup Engine
│   │   ├── supabase_client.py   # Supabase DB & Sync Handler
│   │   └── config.py            # Environment Configuration
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── index.html               # Main 5-Block Tool Page
│   ├── admin/
│   │   └── index.html           # Admin Analytics Console
│   ├── css/
│   │   ├── style.css            # Design System & Theme Variables
│   │   └── components.css       # Result Table, Hero & Layouts
│   ├── js/
│   │   ├── app.js               # Frontend Application Logic & Table Renderer
│   │   ├── supabase-config.js   # Supabase Real-Time Event Listener
│   │   └── ui.js                # Theme, Ctrl+K Search & Modal Handlers
│   └── assets/
│       └── logo.svg
└── README.md
```

---

## 🚀 Quick Start Guide

### 1. Install Backend Dependencies & Start Server
```bash
cd backend
pip install -r requirements.txt
python -m uvicorn app.main:app --reload --port 8000
```

### 2. Launch Frontend
Open `frontend/index.html` in any web browser or serve via any static web server.
To view admin panel, open `frontend/admin/index.html`.
