# ToolVerse (ToolShope) Platform

A modular Flask-based web platform hosting **85+ online utilities** across 8 categories (PDF Tools, Image Editing, Website Management, Text Analysis, Development, Calculators, Domains, and SEO/Meta Tools), complete with a Customer Dashboard and an Admin Management Panel.

---

## Features

- **Modular Tool Engine (`tools/`)**: 85 standalone tool modules integrated into a unified Flask application.
- **Public Portal**: Homepage, All Tools directory, Category pages, Blog, Pricing, Contact, and SEO-friendly tool landing pages.
- **Customer Dashboard**: Account registration/login, saved Favorites (bookmarks), usage tracking against daily plan limits, and subscription/billing views.
- **Admin Panel**: Tool management, category & menu management, user/team management, blog & static page editor, media manager, URL redirects, code injections, SMTP email settings, and Stripe payment settings.
- **Security & Production Controls**:
  - Environment-based configuration (`DevelopmentConfig` / `ProductionConfig`).
  - `HttpOnly`, `SameSite=Lax`, and production `Secure` session cookies.
  - `MAX_CONTENT_LENGTH` upload cap (`100 MB`).
  - Cross-site CSRF/Origin request validation middleware.

---

## Technology Stack

- **Backend**: Python 3, Flask 3.1.3, Werkzeug 3.1.9, FastAPI/Uvicorn (for tool microservices)
- **Database**: SQLite (`backend/database/app.db`, schema in `backend/database/schema.sql`)
- **Frontend**: Jinja2 templates, Vanilla JavaScript, HTML5, CSS3
- **Document & Media Processing**: PyMuPDF, pypdf, pdf2docx, reportlab, python-docx, python-pptx, openpyxl, Pillow, pillow-heif, opencv-python-headless, yt-dlp
- **Production WSGI**: Gunicorn (Linux/containers) or Waitress (Windows)

---

## Project Structure

```text
ToolVerse_Admin_Screens/
├── backend/
│   ├── app.py                  # Flask application factory (create_app)
│   ├── config/settings.py      # Config, DevelopmentConfig, ProductionConfig
│   ├── database/schema.sql     # SQLite database schema
│   ├── routes/                 # admin_routes.py, user_routes.py, api_routes.py
│   ├── services/               # Auth, DB, Email, Payment, Tool loader, etc.
│   └── tests/                  # Verification scripts
├── frontend/
│   ├── templates / *.html      # Jinja2 public, customer, and admin templates
│   └── static/                 # CSS, JS, images, icons, uploads
├── tools/                      # 85 modular tool packages organized by category
├── database/                   # Database package & schema
├── .env.example                # Environment variable template
├── .gitignore                  # Git exclusion rules
├── requirements.txt            # Pinned Python dependencies
├── run.py                      # Development / environment-aware entrypoint
└── wsgi.py                     # Production WSGI entrypoint
```

---

## Installation

1. **Clone the repository**
   ```bash
   git clone <your-repository-url>
   cd ToolVerse_Admin_Screens
   ```

2. **Create and activate a virtual environment**
   ```bash
   python -m venv venv
   # Windows:
   venv\Scripts\activate
   # Linux / macOS:
   source venv/bin/activate
   ```

3. **Install Python dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **System Dependency (Optional for Video Tools)**
   Media download/remux tools (`yt-dlp`) require `ffmpeg` installed and available on the system `PATH` (or in the tool's `backend/bin/` directory on Windows).

---

## Environment Setup

Copy `.env.example` to `.env` and configure your values:

```bash
cp .env.example .env
```

Generate a strong `SECRET_KEY` for production:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Update `.env` with your `SECRET_KEY` and optional SMTP / Stripe credentials. **Never commit `.env` to version control.**

---

## Database Setup

The application uses SQLite (`backend/database/app.db`) and initializes/migrates tables automatically from `backend/database/schema.sql` on startup.

> **Note:** Local database files (`*.db`, `*.sqlite`) and backups are excluded from Git via `.gitignore` to protect user data and credentials.

---

## Running the Application

### Development
```bash
python run.py
```
Default local URL: `http://127.0.0.1:5000`

### Production (WSGI)
- **Linux / macOS / Containers:**
  ```bash
  gunicorn -w 4 -b 0.0.0.0:5000 wsgi:app
  ```
- **Windows Server:**
  ```bash
  waitress-serve --port=5000 wsgi:app
  ```

---

## Testing

Verification and audit scripts are located in `backend/tests/`. To run a smoke test against the Flask app using the test client:

```bash
python -c "from backend.app import create_app; app = create_app(); client = app.test_client(); print(client.get('/').status_code)"
```

---

## Security Notes

- Always set `FLASK_ENV=production`, `FLASK_DEBUG=0`, and a unique `SECRET_KEY` in `.env` before deploying.
- Set `SESSION_COOKIE_SECURE=1` when serving over HTTPS.
- Configure SMTP and Stripe keys via `.env` or the Admin Panel settings rather than hardcoding them in source files.
