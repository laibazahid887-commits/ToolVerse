from typing import Dict, Any, Optional, List
from backend.config.settings import Config
from backend.services.database_service import database_service



TEMPLATES_DIR = Config.FRONTEND_DIR / "public"
if not TEMPLATES_DIR.exists() and (Config.BASE_DIR / "app" / "templates" / "public").exists():
    TEMPLATES_DIR = Config.BASE_DIR / "app" / "templates" / "public"

TEMPLATE_FILE_MAP = {
    "home": "home.html",
    "all-tools": "all-tools.html",
    "pricing": "pricing.html",
    "about": "about.html",
    "contact": "contact.html",
    "privacy": "privacy.html",
    "terms": "terms.html",
    "security": "security.html",
}

DEFAULT_PAGES_DATA = [
    {
        "id": "home",
        "name": "Home Landing Page",
        "slug": "/",
        "icon": "home",
        "type": "Core Landing",
        "title": "ToolVerse — Free On-Device Online Tools & Utilities",
        "meta_description": "Discover fast, private browser utilities running on-device with zero server logging and instant execution.",
        "keywords": "online tools, developer utilities, image converter, calculators, json viewer, free tools",
        "hero_heading": "Next-Gen Utilities Engine for the Modern Web",
        "hero_subheading": "Fast, privacy-safe developer & creator tools that process everything directly on-device with zero server latency.",
        "cta_text": "Explore Tools",
        "cta_link": "/all-tools",
        "status": "Published",
        "show_search": 1,
        "show_categories": 1,
        "show_tools": 1,
        "show_faq": 1
    },
    {
        "id": "all-tools",
        "name": "All Tools Directory",
        "slug": "/all-tools",
        "icon": "grid_view",
        "type": "Directory Catalog",
        "title": "All Tools & Utilities Directory — ToolVerse",
        "meta_description": "Explore our complete directory of fast on-device utilities across categories with instant search.",
        "keywords": "tools directory, all utilities, online converters, calculators",
        "hero_heading": "Explore All Online Tools",
        "hero_subheading": "Discover fast, on-device utilities running in your browser with zero server logging and instant execution.",
        "cta_text": "View Categories",
        "cta_link": "/#categories",
        "status": "Published",
        "show_search": 1,
        "show_categories": 1,
        "show_tools": 1,
        "show_faq": 0
    },
    {
        "id": "pricing",
        "name": "Pricing & Plans",
        "slug": "/pricing",
        "icon": "payments",
        "type": "Commercial",
        "title": "Pricing & API Subscriptions — ToolVerse",
        "meta_description": "Simple, transparent pricing for developers and power users. 100% free on-device browser tools.",
        "keywords": "api pricing, developer subscriptions, high volume tools",
        "hero_heading": "Simple, Transparent Pricing",
        "hero_subheading": "Always 100% free for browser use. Scale seamlessly with developer API keys.",
        "cta_text": "Get Started",
        "cta_link": "/register",
        "status": "Published",
        "show_search": 0,
        "show_categories": 0,
        "show_tools": 0,
        "show_faq": 1
    },
    {
        "id": "about",
        "name": "About Us",
        "slug": "/about",
        "icon": "info",
        "type": "Brand Story",
        "title": "About ToolVerse — Mission & Speed Engineering",
        "meta_description": "Learn how ToolVerse was built to bring fast, privacy-first tools directly to developers and creators.",
        "keywords": "about toolverse, privacy tools mission, fast web utilities",
        "hero_heading": "Engineered for Privacy & Speed",
        "hero_subheading": "Building the open toolkit for creators and developers worldwide.",
        "cta_text": "Join Community",
        "cta_link": "https://discord.gg/toolverse",
        "status": "Published",
        "show_search": 0,
        "show_categories": 0,
        "show_tools": 0,
        "show_faq": 0
    },
    {
        "id": "contact",
        "name": "Contact & Support",
        "slug": "/contact",
        "icon": "mail",
        "type": "Support Desk",
        "title": "Contact Support & Community — ToolVerse",
        "meta_description": "Get in touch with the ToolVerse engineering team for questions, feature requests, or partnerships.",
        "keywords": "contact support, help desk, feedback",
        "hero_heading": "Get in Touch with ToolVerse",
        "hero_subheading": "Have a question, feedback, or a tool request? Reach out to our engineering team.",
        "cta_text": "Send Message",
        "cta_link": "#contact-form",
        "status": "Published",
        "show_search": 0,
        "show_categories": 0,
        "show_tools": 0,
        "show_faq": 1
    },
    {
        "id": "privacy",
        "name": "Privacy Policy",
        "slug": "/privacy",
        "icon": "security",
        "type": "Legal Policy",
        "title": "Privacy Policy & Zero-Logging Guarantee — ToolVerse",
        "meta_description": "Our strict privacy commitment: your files and computations never leave your browser device.",
        "keywords": "privacy policy, zero logging, client side privacy",
        "hero_heading": "Zero-Logging Privacy Guarantee",
        "hero_subheading": "Your data, files, and calculations belong to you and never touch our servers.",
        "cta_text": "Learn More",
        "cta_link": "/security",
        "status": "Published",
        "show_search": 0,
        "show_categories": 0,
        "show_tools": 0,
        "show_faq": 0
    },
    {
        "id": "terms",
        "name": "Terms of Service",
        "slug": "/terms",
        "icon": "gavel",
        "type": "Legal Policy",
        "title": "Terms of Service & Usage Guidelines — ToolVerse",
        "meta_description": "Terms and conditions governing the use of ToolVerse online tools, APIs, and services.",
        "keywords": "terms of service, legal usage, terms and conditions",
        "hero_heading": "Terms of Service",
        "hero_subheading": "Simple, fair terms governing your usage of ToolVerse products and APIs.",
        "cta_text": "Contact Legal",
        "cta_link": "/contact",
        "status": "Published",
        "show_search": 0,
        "show_categories": 0,
        "show_tools": 0,
        "show_faq": 0
    },
    {
        "id": "security",
        "name": "Security Shield",
        "slug": "/security",
        "icon": "verified_user",
        "type": "Security Whitepaper",
        "title": "Security Architecture & On-Device Isolation — ToolVerse",
        "meta_description": "Deep dive into our client-side sandboxing and cryptographic on-device security measures.",
        "keywords": "security whitepaper, on-device isolation, sandbox security",
        "hero_heading": "Bank-Grade On-Device Security",
        "hero_subheading": "Military-grade browser sandboxing and memory safety for all client tools.",
        "cta_text": "Verify Status",
        "cta_link": "#status",
        "status": "Published",
        "show_search": 0,
        "show_categories": 0,
        "show_tools": 0,
        "show_faq": 0
    }
]

class PageSettingsService:
    def __init__(self):
        self.init_table()

    def init_table(self):
        with database_service.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS page_settings (
                    id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    slug TEXT NOT NULL,
                    title TEXT NOT NULL,
                    meta_description TEXT,
                    keywords TEXT,
                    hero_heading TEXT,
                    hero_subheading TEXT,
                    cta_text TEXT,
                    cta_link TEXT,
                    status TEXT DEFAULT 'Published',
                    show_search INTEGER DEFAULT 1,
                    show_categories INTEGER DEFAULT 1,
                    show_tools INTEGER DEFAULT 1,
                    show_faq INTEGER DEFAULT 1,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
            """)
            conn.commit()

            # Seed default pages if not existing
            cursor.execute("SELECT COUNT(*) FROM page_settings")
            count = cursor.fetchone()[0]
            if count == 0:
                for p in DEFAULT_PAGES_DATA:
                    cursor.execute("""
                        INSERT INTO page_settings (
                            id, name, slug, title, meta_description, keywords,
                            hero_heading, hero_subheading, cta_text, cta_link,
                            status, show_search, show_categories, show_tools, show_faq
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, (
                        p["id"], p["name"], p["slug"], p["title"], p["meta_description"],
                        p.get("keywords", ""), p.get("hero_heading", ""), p.get("hero_subheading", ""),
                        p.get("cta_text", ""), p.get("cta_link", ""), p.get("status", "Published"),
                        p.get("show_search", 1), p.get("show_categories", 1), p.get("show_tools", 1),
                        p.get("show_faq", 1)
                    ))
                conn.commit()

    def get_all_pages(self) -> List[Dict[str, Any]]:
        with database_service.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM page_settings ORDER BY id ASC")
            rows = cursor.fetchall()
            if not rows:
                return DEFAULT_PAGES_DATA
            
            result = []
            icons_map = {p["id"]: p.get("icon", "description") for p in DEFAULT_PAGES_DATA}
            type_map = {p["id"]: p.get("type", "Standard Page") for p in DEFAULT_PAGES_DATA}
            
            for r in rows:
                d = dict(r)
                d["icon"] = icons_map.get(d["id"], "description")
                d["type"] = type_map.get(d["id"], "Standard Page")
                result.append(d)
            return result

    def get_page(self, page_id: str) -> Optional[Dict[str, Any]]:
        with database_service.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM page_settings WHERE id = ? OR slug = ?", (page_id, page_id))
            r = cursor.fetchone()
            if not r:
                return None
            d = dict(r)
            icons_map = {p["id"]: p.get("icon", "description") for p in DEFAULT_PAGES_DATA}
            d["icon"] = icons_map.get(d["id"], "description")
            return d

    def save_page(self, page_id: str, data: Dict[str, Any]) -> Dict[str, Any]:
        def bool_or_none(key):
            if key in data:
                val = data[key]
                if isinstance(val, str):
                    return 1 if val.lower() in ["1", "true", "on", "yes"] else 0
                return 1 if val else 0
            return None

        title_val = data.get("title") if "title" in data else data.get("seo_title")
        keywords_val = data.get("keywords") if "keywords" in data else data.get("meta_keywords")

        with database_service.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE page_settings SET
                    name = COALESCE(?, name),
                    title = COALESCE(?, title),
                    meta_description = COALESCE(?, meta_description),
                    keywords = COALESCE(?, keywords),
                    hero_heading = COALESCE(?, hero_heading),
                    hero_subheading = COALESCE(?, hero_subheading),
                    cta_text = COALESCE(?, cta_text),
                    cta_link = COALESCE(?, cta_link),
                    status = COALESCE(?, status),
                    show_search = COALESCE(?, show_search),
                    show_categories = COALESCE(?, show_categories),
                    show_tools = COALESCE(?, show_tools),
                    show_faq = COALESCE(?, show_faq),
                    updated_at = CURRENT_TIMESTAMP
                WHERE id = ? OR slug = ?
            """, (
                data.get("name"),
                title_val,
                data.get("meta_description"),
                keywords_val,
                data.get("hero_heading"),
                data.get("hero_subheading"),
                data.get("cta_text"),
                data.get("cta_link"),
                data.get("status"),
                bool_or_none("show_search"),
                bool_or_none("show_categories"),
                bool_or_none("show_tools"),
                bool_or_none("show_faq"),
                page_id,
                page_id
            ))
            conn.commit()
            return {"success": True, "page": self.get_page(page_id)}

    def save_page_settings(self, page_id: str, data: Dict[str, Any]) -> Dict[str, Any]:
        return self.save_page(page_id, data)


    def get_template_source(self, page_id: str) -> Dict[str, Any]:
        filename = TEMPLATE_FILE_MAP.get(page_id)
        if not filename:
            return {"success": False, "error": f"Template file for page '{page_id}' not found."}

        target_file = TEMPLATES_DIR / filename
        if not target_file.exists():
            return {"success": False, "error": f"File {filename} does not exist on disk."}

        try:
            content = target_file.read_text(encoding="utf-8")
            return {"success": True, "filename": filename, "content": content}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def resolve_page_id(self, path: str) -> str:
        clean_path = path.strip().split("?")[0].rstrip("/")
        if not clean_path or clean_path == "":
            return "home"
        clean_path = clean_path.lstrip("/")
        return clean_path if clean_path in TEMPLATE_FILE_MAP else "home"

    def save_live_page_content(self, path_or_id: str, data: Dict[str, Any]) -> Dict[str, Any]:
        page_id = self.resolve_page_id(path_or_id) if "/" in path_or_id or path_or_id == "" else path_or_id
        if page_id not in TEMPLATE_FILE_MAP:
            page_id = "home"

        # Update SQLite settings if provided
        res = self.save_page(page_id, data)

        # If live HTML snippet or updated hero is provided, we can also patch the file or confirm
        return {"success": True, "page_id": page_id, "message": f"Live changes for '{page_id}' saved successfully!", "data": res}


page_settings_service = PageSettingsService()
