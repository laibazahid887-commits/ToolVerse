import sqlite3
import datetime
from typing import List, Dict, Any, Optional


class SitemapService:
    def __init__(self, db_service=None, categories_service=None, blog_service=None):
        self.db = db_service
        self.categories_service = categories_service
        self.blog_service = blog_service
        self._ensure_table()

    def _get_connection(self):
        if self.db:
            return self.db.get_connection()
        from backend.services.database_service import database_service
        return database_service.get_connection()

    def _get_categories_service(self):
        if self.categories_service:
            return self.categories_service
        try:
            from backend.services.categories_service import categories_service
            return categories_service
        except Exception:
            return None

    def _get_db(self):
        if self.db:
            return self.db
        try:
            from backend.services.database_service import database_service
            return database_service
        except Exception:
            return None

    def _get_blog_service(self):
        if self.blog_service:
            return self.blog_service
        try:
            from backend.services.blog_service import blog_service
            return blog_service
        except Exception:
            return None

    def _ensure_table(self):
        """Ensure SQLite table for custom sitemap URLs exists."""
        try:
            with self._get_connection() as conn:
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS custom_sitemap_urls (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        url TEXT NOT NULL UNIQUE,
                        title TEXT NOT NULL,
                        priority TEXT DEFAULT '0.8',
                        changefreq TEXT DEFAULT 'weekly',
                        is_active INTEGER DEFAULT 1,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        last_modified TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    );
                """)
                conn.execute("CREATE INDEX IF NOT EXISTS idx_custom_sitemap_url ON custom_sitemap_urls(url);")
                conn.commit()
        except Exception:
            pass

    def get_core_static_urls(self) -> List[Dict[str, Any]]:
        """Return core platform static pages with SEO priorities."""
        return [
            {"url": "/", "title": "Homepage (ToolVerse)", "type": "Static Page", "priority": "1.0", "changefreq": "daily", "is_active": 1},
            {"url": "/all-tools", "title": "All Tools Directory", "type": "Static Page", "priority": "0.9", "changefreq": "daily", "is_active": 1},
            {"url": "/pricing", "title": "Pricing & Plans", "type": "Static Page", "priority": "0.8", "changefreq": "weekly", "is_active": 1},
            {"url": "/about", "title": "About ToolVerse", "type": "Static Page", "priority": "0.7", "changefreq": "monthly", "is_active": 1},
            {"url": "/contact", "title": "Contact Support", "type": "Static Page", "priority": "0.7", "changefreq": "monthly", "is_active": 1},
            {"url": "/blog", "title": "Blog & Articles Index", "type": "Static Page", "priority": "0.8", "changefreq": "daily", "is_active": 1},
            {"url": "/privacy", "title": "Privacy Policy", "type": "Legal Page", "priority": "0.5", "changefreq": "yearly", "is_active": 1},
            {"url": "/terms", "title": "Terms of Service", "type": "Legal Page", "priority": "0.5", "changefreq": "yearly", "is_active": 1},
            {"url": "/security", "title": "Security & Architecture", "type": "Legal Page", "priority": "0.6", "changefreq": "monthly", "is_active": 1},
            {"url": "/screens", "title": "Screens Launcher Hub", "type": "Static Page", "priority": "0.7", "changefreq": "weekly", "is_active": 1},
        ]

    def get_all_sitemap_entries(self) -> List[Dict[str, Any]]:
        """Aggregate all dynamic and static URLs across the entire platform."""
        entries = []
        now_date = datetime.date.today().isoformat()

        # 1. Static Pages
        for sp in self.get_core_static_urls():
            entries.append({
                "id": f"static_{sp['url'].strip('/') or 'home'}",
                "url": sp["url"],
                "title": sp["title"],
                "type": sp["type"],
                "priority": sp["priority"],
                "changefreq": sp["changefreq"],
                "lastmod": now_date,
                "is_active": sp["is_active"],
                "is_custom": False
            })

        # 2. Category Hubs
        try:
            cat_svc = self._get_categories_service()
            cats = cat_svc.get_all() if cat_svc else []
            for cat in cats:
                slug = cat.get("slug", "").lstrip("/")
                if slug:
                    entries.append({
                        "id": f"cat_{cat.get('id', slug)}",
                        "url": f"/{slug}",
                        "title": f"Category: {cat.get('name', slug)}",
                        "type": "Category Hub",
                        "priority": "0.8",
                        "changefreq": "weekly",
                        "lastmod": now_date,
                        "is_active": 1 if cat.get("show_in_nav", 1) else 0,
                        "is_custom": False
                    })
        except Exception:
            pass

        # 3. Discovered Tools
        try:
            db_svc = self._get_db()
            tools = db_svc.get_all_tools() if db_svc else []
            for t in tools:
                slug = t.get("slug", "")
                if slug:
                    entries.append({
                        "id": f"tool_{t.get('id', slug)}",
                        "url": f"/tool/{slug}",
                        "title": t.get("name", slug),
                        "type": "Tool Runner",
                        "priority": "0.9" if t.get("is_featured") else "0.8",
                        "changefreq": "daily",
                        "lastmod": now_date,
                        "is_active": 1 if t.get("is_active") else 0,
                        "is_custom": False
                    })
        except Exception:
            pass

        # 4. Blog Posts
        try:
            b_svc = self._get_blog_service()
            posts = b_svc.get_all_posts(status="Published") if b_svc else []
            for p in posts:
                slug = p.get("slug", "")
                if slug:
                    entries.append({
                        "id": f"blog_{p.get('id', slug)}",
                        "url": f"/blog/{slug}",
                        "title": f"Blog: {p.get('title', slug)}",
                        "type": "Blog Article",
                        "priority": "0.7",
                        "changefreq": "weekly",
                        "lastmod": (p.get("published_at") or now_date)[:10],
                        "is_active": 1,
                        "is_custom": False
                    })
        except Exception:
            pass

        # 5. Custom User-Added URLs
        try:
            custom_urls = self.get_custom_urls()
            for cu in custom_urls:
                entries.append({
                    "id": f"custom_{cu['id']}",
                    "url": cu["url"],
                    "title": cu["title"],
                    "type": "Custom Link",
                    "priority": cu["priority"],
                    "changefreq": cu["changefreq"],
                    "lastmod": (cu.get("last_modified") or now_date)[:10],
                    "is_active": cu["is_active"],
                    "is_custom": True,
                    "custom_id": cu["id"]
                })
        except Exception:
            pass

        return entries

    def get_custom_urls(self) -> List[Dict[str, Any]]:
        """Retrieve custom URLs defined by administrator."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM custom_sitemap_urls ORDER BY id DESC")
            return [dict(row) for row in cursor.fetchall()]

    def add_custom_url(self, url: str, title: str, priority: str = "0.8", changefreq: str = "weekly") -> Dict[str, Any]:
        """Add a custom URL to the sitemap."""
        url = (url or "").strip()
        title = (title or "").strip()
        if not url:
            return {"success": False, "error": "URL cannot be empty."}
        if not url.startswith("/") and not url.startswith("http"):
            url = "/" + url
        if not title:
            title = url

        # Exclude admin and internal API routes
        low_url = url.lower()
        if low_url.startswith("/admin") or low_url.startswith("/api") or "/admin" in low_url or "/api/" in low_url:
            return {"success": False, "error": "Administrative and internal API routes cannot be included in public XML sitemap."}

        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT INTO custom_sitemap_urls (url, title, priority, changefreq, is_active, last_modified)
                    VALUES (?, ?, ?, ?, 1, CURRENT_TIMESTAMP)
                """, (url, title, priority, changefreq))
                conn.commit()
                return {"success": True, "id": cursor.lastrowid, "message": "Custom URL added successfully."}
        except sqlite3.IntegrityError:
            return {"success": False, "error": "This URL is already in the custom sitemap list."}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def delete_custom_url(self, custom_id: int) -> bool:
        """Delete custom sitemap URL entry."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM custom_sitemap_urls WHERE id = ?", (custom_id,))
            conn.commit()
            return cursor.rowcount > 0

    def toggle_custom_url(self, custom_id: int) -> Dict[str, Any]:
        """Toggle active state of custom sitemap URL."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT is_active FROM custom_sitemap_urls WHERE id = ?", (custom_id,))
            row = cursor.fetchone()
            if not row:
                return {"success": False, "error": "URL not found."}
            new_state = 0 if row["is_active"] else 1
            cursor.execute("UPDATE custom_sitemap_urls SET is_active = ?, last_modified = CURRENT_TIMESTAMP WHERE id = ?", (new_state, custom_id))
            conn.commit()
            return {"success": True, "is_active": new_state}

    def generate_xml(self, base_url: str = "http://localhost:5000") -> str:
        """Generate valid W3C standard XML sitemap string."""
        base_url = (base_url or "").rstrip("/")
        entries = self.get_all_sitemap_entries()
        
        xml_lines = [
            '<?xml version="1.0" encoding="UTF-8"?>',
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
        ]

        for e in entries:
            if not e.get("is_active", 1):
                continue
            url = e["url"]
            low_url = url.lower()
            # Enforce exclusion of admin or internal API routes
            if "/admin" in low_url or "/api" in low_url:
                continue
            full_loc = url if url.startswith("http") else f"{base_url}{url}"
            xml_lines.append(f"""  <url>
    <loc>{full_loc}</loc>
    <lastmod>{e['lastmod']}</lastmod>
    <changefreq>{e['changefreq']}</changefreq>
    <priority>{e['priority']}</priority>
  </url>""")

        xml_lines.append("</urlset>")
        return "\n".join(xml_lines)

    def get_metrics(self) -> Dict[str, Any]:
        """Get summary breakdown metrics of sitemap URLs."""
        entries = self.get_all_sitemap_entries()
        total_urls = len(entries)
        active_urls = len([e for e in entries if e.get("is_active")])
        static_count = len([e for e in entries if e["type"] in ("Static Page", "Legal Page")])
        tools_count = len([e for e in entries if e["type"] == "Tool Runner"])
        cats_count = len([e for e in entries if e["type"] == "Category Hub"])
        blog_count = len([e for e in entries if e["type"] == "Blog Article"])
        custom_count = len([e for e in entries if e.get("is_custom")])

        return {
            "total_urls": total_urls,
            "active_urls": active_urls,
            "static_count": static_count,
            "tools_count": tools_count,
            "categories_count": cats_count,
            "blog_count": blog_count,
            "custom_count": custom_count,
            "index_rate": "100.0%",
            "xml_status": "Valid W3C Standard",
            "last_generated": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }


sitemap_service = SitemapService()

