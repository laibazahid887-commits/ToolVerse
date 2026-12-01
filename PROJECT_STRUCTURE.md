# 🌐 ToolVerse Platform — Complete Project Architecture & File Directory Guide

> **Official Documentation & Technical Reference Manual**  
> *Everything you need to know about the project structure, every folder, file purposes, dependencies, and execution workflow.*

---

## 📑 Table of Contents
1. [Architecture Overview](#1-architecture-overview)
2. [Master Directory Structure](#2-master-directory-structure)
3. [Frontend System (`frontend/`)](#3-frontend-system-frontend)
   - [Public Web Screens (`frontend/public/`)](#a-public-website-frontendpublic)
   - [Admin Control Center (`frontend/admin/`)](#b-admin-control-center-frontendadmin)
   - [Admin Shell Layout & Components (`frontend/components/`)](#c-admin-shell-components-frontendcomponents)
   - [Static Assets (`frontend/static/`)](#d-static-assets-frontendstatic)
4. [Backend System (`backend/`)](#4-backend-system-backend)
   - [Application Entry & Factory (`backend/app.py` & `run.py`)](#a-entry-point--factory)
   - [HTTP Routes & Blueprints (`backend/routes/`)](#b-http-routes--blueprints-backendroutes)
   - [Core Business Logic & Services (`backend/services/`)](#c-core-services--engines-backendservices)
   - [Database Layer (`backend/database/`)](#d-database-layer-backenddatabase)
   - [Data Models (`backend/models/`)](#e-data-models-backendmodels)
   - [Configuration (`backend/config/`)](#f-configuration-backendconfig)
5. [Tools Engine (`tools/`)](#5-tools-engine-tools)
6. [How the System Works (Request Lifecycle & Data Flow)](#6-how-the-system-works-request-lifecycle)
7. [Developer Guidelines (How to Add/Edit Features Safely)](#7-developer-guidelines)

---

## 1. Architecture Overview

ToolVerse is built on a **Modular Micro-Component Architecture** using Python (Flask) for the backend and Vanilla HTML/CSS/Tailwind + JavaScript for the frontend.

```mermaid
graph TD
    Client[Client Browser] <--> Server[Flask Application Server]
    
    subgraph Frontend [Frontend Presentation Layer]
        P[frontend/public - Dedicated Screen Folders]
        A[frontend/admin - Dedicated Screen Folders]
        C[frontend/components - Reusable Components]
        S[frontend/static - CSS, JS, Assets]
    end

    subgraph Backend [Backend Service Layer]
        R[backend/routes - User, Admin, API]
        SV[backend/services - DB, Telemetry, AI, Auth]
        DB[(backend/database - SQLite WAL Mode)]
    end

    subgraph ToolsEngine [Tools Execution Engine]
        T[tools/ - 13 Category Engines]
    end

    Server <--> Frontend
    Server <--> Backend
    Backend <--> DB
    Backend <--> ToolsEngine
```

---

## 2. Master Directory Structure

```text
TOOLSHOPE/
└── ToolVerse_Admin_Screens/
    ├── frontend/                           # 100% UI, Templates & Client Assets
    │   ├── public/                         # Public Website Screens (Dedicated Folders)
    │   ├── admin/                          # Admin Management Screens (Dedicated Folders)
    │   ├── components/                     # Admin Shell Master Layout Components
    │   ├── static/                         # Static Assets (CSS, JS, Images, Icons)
    │   └── base.html                       # Master Base Layout for Admin Panel
    │
    ├── backend/                            # 100% Business Logic, APIs & Database
    │   ├── config/                         # Configuration & Environment Settings
    │   ├── database/                       # Active Database (app.db) & Schema (schema.sql)
    │   ├── models/                         # Python Dataclass / ORM Models
    │   ├── routes/                         # Flask Blueprint Route Handlers
    │   ├── services/                       # Database, Auth, Telemetry, AI & CMS Services
    │   ├── app.py                          # Flask App Factory & Blueprint Registration
    │   └── __init__.py
    │
    ├── tools/                              # Core Python Tools & Utility Engines (100% Isolated)
    │   ├── IMAGE EDITING TOOLS/
    │   ├── Online Calculators/
    │   ├── Domains Tools/
    │   ├── ToolsMeta Tags Tools/
    │   ├── Website Management Tools/
    │   └── Other Tools/
    │
    ├── .env                                # Local Environment Variables & Secrets
    ├── .env.example                        # Template for Environment Variables
    ├── FRONTEND_ARCHITECTURE_RULES.md      # Mandatory Architecture & Component Rules
    ├── PROJECT_STRUCTURE.md                # This Complete Structure & Architecture Guide
    ├── requirements.txt                    # Python Dependencies
    └── run.py                              # Server Bootstrapper / Execution Entry
```

---

## 3. Frontend System (`frontend/`)

### A. Public Website (`frontend/public/`)
Har screen ek **dedicated folder** mein organized hai jisme `index.html` orchestrator aur `components/` sub-components hain:

| Folder / File Path | Screen Name | Function & Purpose |
| :--- | :--- | :--- |
| `home/index.html` | **Home Landing Page** | Main hero, live search, featured tools grid, categories showcase, real-time telemetry ticker, and FAQs. |
| `all_tools/index.html` | **All Tools Directory** | Full searchable catalog of all tools with live category filtering, speed tags, and direct launch buttons. |
| `pricing/index.html` | **Pricing & Plans** | Free vs Pro tier comparisons, monthly/yearly toggle, feature checklist, and checkout triggers. |
| `about/index.html` | **About Mission** | Company values, security ethos (100% client-side privacy), roadmap, and platform milestones. |
| `contact/index.html` | **Contact & Support** | Interactive support form, FAQ accordion, direct email, and security reporting portal. |
| `blog/index.html` | **Blog & Insights** | Developer blog list, category filter pills, featured articles hero, and newsletter subscription. |
| `blog_detail/index.html` | **Article Reader** | Single article view with table of contents, author badge, reading time, and social share actions. |
| `dashboard/index.html` | **User Dashboard** | Logged-in user hub: recent runs, usage quotas, favorite tools, and API key manager. |
| `login/index.html` | **User / Admin Login** | Unified glassmorphic authentication screen with tabbed quick logins and validation. |
| `register/index.html` | **Sign Up Page** | New account creation with live password strength checker and terms consent. |
| `forgot_password/index.html` | **Password Reset** | Secure token-based password recovery screen. |
| `privacy/index.html` | **Privacy Policy** | Legal statement outlining zero-data-retention and on-device processing guarantees. |
| `terms/index.html` | **Terms of Service** | Usage terms, API rate limits, and intellectual property terms. |
| `security/index.html` | **Security Shield** | Security telemetry dashboard, SHA-256 verification details, and sandbox guarantees. |
| `screens_launcher/index.html` | **Screens Showcase** | Visual launcher grid to test all 25+ application screens in 1 click. |
| `categories/<name>/index.html` | **13 Category Hubs** | Dedicated category landing pages (PDF, Image Editing, Calculators, Domains, Keywords, Meta Tags, etc.). |
| `components/` | **Public Sub-Components** | Modular component snippets used across public screens (hero sections, pricing cards, tool grids). |
| `header.html` | **Universal Public Navbar** | Glassmorphic navigation bar with category dropdowns, search bar, and auth buttons. |
| `footer.html` | **Universal Public Footer** | Dark theme footer with categorized links, newsletter, status badge, and copyright. |
| `tool_master_layout.html` | **Tool Execution Shell** | Universal master layout wrapper for executing individual interactive tools. |

---

### B. Admin Control Center (`frontend/admin/`)
Admin screens complete telemetry, CMS, user management, and configuration provide karti hain:

| Folder / File Path | Screen Name | Function & Purpose |
| :--- | :--- | :--- |
| `dashboard/index.html` | **Telemetry Dashboard** | 60FPS Chart.js real-time charts, KPI revenue tiles, server response time telemetry, and live audit stream. |
| `users/index.html` | **Website Users & Subscribers** | Pure public registered visitors & subscribers directory (`/admin/users`), subscription plan tier management (Free/Pro), daily quota reset, and account suspensions. |
| `team/index.html` | **Team, Roles & Task Board** | Internal staff management (`/admin/team`), worker account creation with credentials, role assignments (Admin/Manager/Worker/Editor), and task delegation board. |
| `settings/index.html` | **Platform Settings Studio**| Tabbed global configuration: General branding, Rate limits & quotas, SEO/Meta defaults, and Security toggles. |
| `tools_directory/index.html` | **Tools Registry Manager** | Enable/Disable tools, toggle public visibility, edit pricing models (Free/Pro), and rescan tools. |
| `categories/index.html` | **Category Hubs Editor** | Manage category names, slugs, icons, navigation visibility, and tool counts. |
| `blog_posts/index.html` | **Blog CMS Post Manager** | Article management table, publication status toggle (Draft/Published), featured tags, and post deletion. |
| `blog_compose/index.html` | **AI Article Studio** | 2-Column article editor with Gemini AI topic generation, headline suggestions, and SEO scoring. |
| `page_builder/index.html` | **CMS Page Builder** | Live browser simulator, heading editor, meta tag editor, and offline template source code editor. |
| `menus/index.html` | **Navigation Menus Builder** | Visual menu manager (`/admin/menus`) for Header Navbar, Footer Quick Links, and Footer Legal menus with Up/Down sequence shifting, active/hidden toggles, and live public website synchronization. |
| `sitemap/index.html` | **Sitemap & SEO Indexer** | Comprehensive sitemap control center (`/admin/sitemap`) with dynamic URL discovery, custom URLs management, priority/changefreq editor, live XML inspector, and Google/Bing search crawler ping dispatcher. |
| `code_injector/index.html` | **Code Injector Studio** | Advanced script & CSS injection studio (`/admin/code-injector`) for header `<head>`, body top `<body>`, body footer `</body>`, and global CSS with targeting rules (All Pages/Home/Tools/Blog) and instant 1-click preset templates (GA4, GTM, Meta Pixel, Live Chat, Custom CSS). |
| `components/` | **Admin Sub-Components** | Modular partials for users, team, menus, sitemap, code injector, tables, chart cards, tab bodies, and modals. |

---

### C. Admin Shell Components (`frontend/components/`)
Ye files Admin master layout (`base.html`) ka hissa hain:
- `header.html` — Admin top navigation bar (search, notifications, admin profile menu).
- `sidebar.html` — Collapsible dark theme navigation sidebar with active page indicators.
- `modals.html` — Universal modal shells for quick alerts and confirmations.
- `toast.html` — Real-time toast notification container for API actions.

---

### D. Static Assets (`frontend/static/`)
- `css/` — Custom typography, animations, glassmorphism filters, and responsive styles.
- `js/` — Client-side scripts (`dashboard.js`, `tools.js`, `categories.js`, `main.js`).
- `images/` — Vector graphics, logos, and illustration assets.

---

## 4. Backend System (`backend/`)

### A. Entry Point & Factory
- `run.py` — Server execution entry point. Environment variables load karta hai aur server ko `http://127.0.0.1:5000` par start karta hai.
- `backend/app.py` — Flask Application Factory (`create_app`). Jinja2 template folder (`frontend/`), static folder (`frontend/static/`), aur blueprints register karta hai.

---

### B. HTTP Routes & Blueprints (`backend/routes/`)
1. **`user_routes.py` (Blueprint: `user`):**
   - Public pages (`/`, `/about`, `/pricing`, `/contact`, `/blog`, `/login`, `/register`, `/screens`, etc.) render karta hai.
   - Category pages (`/category/<slug>`) handle karta hai.
   - Dynamic **`/sitemap.xml`** (Google-compliant XML sitemap generator backed by `sitemap_service`) aur **`/robots.txt`** generate karta hai.
   - Global template context inject karta hai (`inject_global_public_context`) including active custom code injections.
   - Single tool runner routes (`/tool/<slug>`) execute karta hai.

2. **`admin_routes.py` (Blueprint: `admin`, URL Prefix: `/admin`):**
   - Strict role-based protection (`@admin_bp.before_request`).
   - Admin views render karta hai (`/admin/dashboard`, `/admin/users`, `/admin/team`, `/admin/settings`, `/admin/tools`, `/admin/categories`, `/admin/blog`, `/admin/pages`, `/admin/menus`, `/admin/sitemap`, `/admin/code-injector`, `/admin/redirects`, `/admin/media`).
   - Admin action APIs (user CRUD, media upload & batch delete, URL redirects CRUD, sitemap URLs, code injection CRUD, settings update, blog AI generator).

3. **`api_routes.py` (Blueprint: `api`, URL Prefix: `/api`):**
   - REST endpoints for tools registry (`/api/tools`, `/api/tools/rescan`, `/api/tools/<id>/toggle-active`).
   - Telemetry analytics endpoints.

---

### C. Core Services & Engines (`backend/services/`)
- **`database_service.py` (`DatabaseService`):**
  - High-performance SQLite database connection with **WAL Mode**, memory page cache, and busy timeout protection.
  - Automatic performance index management.
  - CRUD operations for Tools, Users, Categories, Tasks, Settings, and Tool Execution Logs.
- **`media_service.py` (`MediaService`):**
  - High-speed digital asset & media management, secure multi-file upload, image dimensions inspection (PIL), taxonomy & folder filtering, instant embed snippet generation (`<img>`, markdown, direct URL), batch deletion.
- **`redirect_service.py` (`RedirectService`):**
  - Zero-latency 301 Permanent / 302 Temporary URL redirection engine, exact/prefix/regex match resolution, live simulator, hit tracking, and anti-loop path protection.
- **`auth_service.py` (`AuthService`):**
  - User registration, password hashing (PBKDF2 / SHA-256), session verification, and role resolution.
- **`sitemap_service.py` (`SitemapService`):**
  - Dynamic W3C XML sitemap generator, custom URL CRUD, priority/change frequency management, and search engine ping dispatcher.
- **`code_injector_service.py` (`CodeInjectorService`):**
  - Database-backed custom code injection engine for Header `<head>`, Body Top `<body>`, Footer `</body>`, and Global CSS with page targeting rules and preset templates.
- **`telemetry_service.py` (`TelemetryService`):**
  - Real-time analytics aggregation, system health telemetry, execution speed metrics, and revenue calculation.
- **`page_settings_service.py` (`PageSettingsService`):**
  - CMS service that reads/writes page settings, titles, headings, SEO keywords, and template source code.
- **`blog_service.py` (`BlogService`):**
  - Article CRUD, filtering, pagination, and publishing workflow.
- **`ai_article_engine.py` (`AIArticleEngine`):**
  - Intelligent article synthesis engine for automated SEO content creation.
- **`tool_dispatcher.py` (`ToolDispatcher`):**
  - Dynamic discovery and isolated execution handler for tools located in `tools/`.
- **`registry_service.py` (`ToolRegistry`):**
  - Scans `tools/` folder, detects metadata, and syncs newly added tools to SQLite.

---

### D. Database Layer (`backend/database/`)
- **`app.db`**: Primary SQLite database file (WAL mode enabled for concurrent reads/writes).
- **`schema.sql`**: Complete database DDL schema defining tables (`tools`, `tool_runs`, `categories`, `page_settings`, `users`, `tasks`, `settings`).

---

### E. Data Models (`backend/models/`)
- `category.py` — Category model with helper methods.
- `tool_record.py` — Tool data model containing pricing, runtime, speed, and status metadata.
- `api_key.py` — API key validation and quota structures.
- `security_log.py` — Security audit trail model.
- `wasm_module.py` — On-device WebAssembly manifest model.

---

### F. Configuration (`backend/config/`)
- `settings.py` (`Config`):
  - Central application configuration: `SECRET_KEY`, `DATABASE_PATH`, `FRONTEND_DIR`, `STATIC_FOLDER`, `DEBUG`, `PORT`.

---

## 5. Tools Engine (`tools/`)

The `tools/` directory contains all individual tool script modules organized by category:
- `IMAGE EDITING TOOLS/` (Compressors, Converters, Resizers, Format changers)
- `Online Calculators/` (Age, Hours, Financial)
- `Domains Tools/` (DNS, Hosting, Whois)
- `ToolsMeta Tags Tools/` (Meta tag generator, analyzer)
- `Website Management Tools/` (Downloader scripts, speed test, sitemap generator)
- `Other Tools/` (Binary converter, credit card generator, text utilities)

> 🛡️ **Golden Rule:** The `tools/` folder contains pure utility logic. It is completely isolated from frontend layout changes.

---

## 6. How the System Works (Request Lifecycle)

### Step 1: User Navigates to a URL (e.g. `/` or `/admin/dashboard`)
1. Request hits Flask routing layer (`backend/routes/user_routes.py` or `admin_routes.py`).
2. Authentication check runs (if Admin route, ensures session role is `"admin"`).

### Step 2: Service Layer Fetches Data
1. Route handler calls `database_service` or `telemetry_service`.
2. Queries execute in sub-millisecond time via optimized SQLite indexes and WAL memory cache.

### Step 3: Jinja2 Orchestrator Renders Modular Template
1. Flask renders `frontend/public/<folder>/index.html` or `frontend/admin/<folder>/index.html`.
2. The orchestrator automatically pulls in its required sub-components from `components/` via `{% include %}`.
3. Clean, fully assembled HTML with Tailwind styling and JS logic is sent back to the browser.

---

## 7. Developer Guidelines

### How to Edit an Existing Page Section:
- **Do NOT edit the whole page in one place.**
- Identify the specific component in `components/<folder>/<component>.html` (e.g. `frontend/admin/components/dashboard/kpi_metrics.html`).
- Edit only that component file. The main `index.html` will automatically reflect the changes.

### How to Add a New Page:
1. Create a new directory under `frontend/public/<page_name>/` or `frontend/admin/<page_name>/`.
2. Create `index.html` as the orchestrator.
3. Place its sub-sections in `frontend/public/components/<page_name>/` or `frontend/admin/components/<page_name>/`.
4. Register the route in `backend/routes/user_routes.py` or `admin_routes.py`.

### How to Add a New Tool:
1. Place the Python tool script inside the appropriate folder in `tools/<Category Name>/<Tool Name>/`.
2. Navigate to Admin Panel ➔ **Tools Manager** ➔ Click **"Rescan Tools"**.
3. The platform will automatically discover the tool and make it active.
