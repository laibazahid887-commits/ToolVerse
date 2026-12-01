import re
import sqlite3
import datetime
from typing import List, Dict, Any, Optional, Tuple

from backend.services.database_service import database_service


class RedirectService:
    def __init__(self, db_service=None):
        self.db = db_service
        self._ensure_table()
        self._seed_default_rules_if_empty()

    def _get_connection(self):
        if self.db:
            return self.db.get_connection()
        return database_service.get_connection()

    def _ensure_table(self):
        """Ensure SQLite table for URL redirect rules exists with performance indexes."""
        try:
            with self._get_connection() as conn:
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS url_redirects (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        source_path TEXT NOT NULL UNIQUE,
                        target_path TEXT NOT NULL,
                        redirect_code INTEGER DEFAULT 301, -- 301, 302, 307, 308
                        match_type TEXT DEFAULT 'exact', -- 'exact', 'prefix', 'regex'
                        hit_count INTEGER DEFAULT 0,
                        last_hit TIMESTAMP,
                        description TEXT DEFAULT '',
                        is_active INTEGER DEFAULT 1,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    );
                """)
                conn.execute("CREATE INDEX IF NOT EXISTS idx_redirects_source ON url_redirects(source_path, is_active);")
                conn.commit()
        except Exception:
            pass

    def _seed_default_rules_if_empty(self):
        """Seed starter helpful URL migration presets if table is empty."""
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT COUNT(*) as cnt FROM url_redirects")
                if cursor.fetchone()["cnt"] == 0:
                    samples = [
                        (
                            "/tools",
                            "/all-tools",
                            301,
                            "exact",
                            "Legacy tools listing page migrated to dynamic directory",
                            1
                        ),
                        (
                            "/features",
                            "/pricing",
                            301,
                            "exact",
                            "Legacy features link redirected to pricing plans",
                            1
                        ),
                        (
                            "/help",
                            "/contact",
                            302,
                            "exact",
                            "Help center alias redirected to contact support",
                            1
                        )
                    ]
                    cursor.executemany("""
                        INSERT INTO url_redirects (source_path, target_path, redirect_code, match_type, description, is_active)
                        VALUES (?, ?, ?, ?, ?, ?)
                    """, samples)
                    conn.commit()
        except Exception:
            pass

    def match_and_resolve(self, request_path: str) -> Optional[Tuple[str, int, int]]:
        """
        Check if an incoming request path matches any active redirect rule.
        Returns: (target_path, redirect_code, redirect_id) or None
        """
        if not request_path:
            return None

        # Exclude internal paths
        path = request_path.strip()
        if (
            path.startswith("/admin") or 
            path.startswith("/api") or 
            path.startswith("/static") or 
            path.startswith("/robots.txt") or 
            path.startswith("/sitemap.xml")
        ):
            return None

        clean_path = path.rstrip("/") if path != "/" else "/"

        with self._get_connection() as conn:
            cursor = conn.cursor()
            # 1. First check exact match (sub-millisecond indexed lookup)
            cursor.execute("""
                SELECT id, target_path, redirect_code, match_type, source_path 
                FROM url_redirects 
                WHERE is_active = 1 AND (source_path = ? OR source_path = ?)
                LIMIT 1
            """, (path, clean_path))
            row = cursor.fetchone()
            
            if row:
                r_id = row["id"]
                target = row["target_path"]
                code = row["redirect_code"] or 301
                # Increment hit counter asynchronously
                self._record_hit(r_id)
                return (target, code, r_id)

            # 2. Check prefix & regex matches
            cursor.execute("""
                SELECT id, source_path, target_path, redirect_code, match_type 
                FROM url_redirects 
                WHERE is_active = 1 AND match_type IN ('prefix', 'regex')
            """)
            non_exact_rules = cursor.fetchall()
            for r in non_exact_rules:
                m_type = r["match_type"]
                src = r["source_path"]
                target = r["target_path"]
                code = r["redirect_code"] or 301
                r_id = r["id"]

                if m_type == "prefix" and path.startswith(src):
                    remainder = path[len(src):]
                    resolved_target = target.rstrip("/") + "/" + remainder.lstrip("/")
                    self._record_hit(r_id)
                    return (resolved_target, code, r_id)

                if m_type == "regex":
                    try:
                        if re.match(src, path):
                            resolved_target = re.sub(src, target, path)
                            self._record_hit(r_id)
                            return (resolved_target, code, r_id)
                    except Exception:
                        pass

        return None

    def _record_hit(self, redirect_id: int):
        """Increment hit count and update last_hit timestamp."""
        try:
            with self._get_connection() as conn:
                conn.execute("""
                    UPDATE url_redirects 
                    SET hit_count = hit_count + 1, last_hit = CURRENT_TIMESTAMP 
                    WHERE id = ?
                """, (redirect_id,))
                conn.commit()
        except Exception:
            pass

    def get_all(self, search: Optional[str] = None, code_filter: Optional[int] = None) -> List[Dict[str, Any]]:
        """Retrieve all redirect rules with optional search and code filter."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            query = "SELECT * FROM url_redirects WHERE 1=1"
            params = []

            if code_filter:
                query += " AND redirect_code = ?"
                params.append(code_filter)

            if search:
                query += " AND (LOWER(source_path) LIKE ? OR LOWER(target_path) LIKE ? OR LOWER(description) LIKE ?)"
                like_term = f"%{search.strip().lower()}%"
                params.extend([like_term, like_term, like_term])

            query += " ORDER BY id DESC"
            cursor.execute(query, params)
            return [dict(row) for row in cursor.fetchall()]

    def get_by_id(self, redirect_id: int) -> Optional[Dict[str, Any]]:
        """Get single redirect rule by ID."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM url_redirects WHERE id = ?", (redirect_id,))
            row = cursor.fetchone()
            return dict(row) if row else None

    def save_redirect(
        self, 
        source_path: str, 
        target_path: str, 
        redirect_code: int = 301, 
        match_type: str = "exact", 
        description: str = "", 
        is_active: int = 1,
        redirect_id: Optional[int] = None
    ) -> Dict[str, Any]:
        """Create or update a redirect rule."""
        source_path = (source_path or "").strip()
        target_path = (target_path or "").strip()
        description = (description or "").strip()
        match_type = (match_type or "exact").strip()
        
        try:
            redirect_code = int(redirect_code)
        except Exception:
            redirect_code = 301

        if not source_path:
            return {"success": False, "error": "Source URL / path is required."}
        if not target_path:
            return {"success": False, "error": "Target destination URL is required."}
        
        # Reject dangerous URI schemes immediately before any normalization
        low_target = target_path.lower()
        if (
            low_target.startswith("javascript:") or 
            low_target.startswith("data:") or 
            low_target.startswith("vbscript:") or
            "javascript:" in low_target
        ):
            return {"success": False, "error": "Invalid target destination scheme. JavaScript/data URIs are prohibited."}

        # Validate HTTP redirect status code
        if redirect_code not in (301, 302, 307, 308):
            redirect_code = 301

        # Ensure starting slash if relative
        if not source_path.startswith("/") and not source_path.startswith("http") and match_type != "regex":
            source_path = "/" + source_path
        if not target_path.startswith("/") and not target_path.startswith("http"):
            target_path = "/" + target_path

        # Prevent circular direct redirect
        if source_path == target_path:
            return {"success": False, "error": "Source URL and Target URL cannot be identical (circular loop)."}

        # Prevent 2-hop circular redirect loops (A -> B where B -> A exists)
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT target_path FROM url_redirects WHERE source_path = ? AND is_active = 1", (target_path,))
                rev = cursor.fetchone()
                if rev and rev["target_path"] == source_path:
                    return {"success": False, "error": f"Circular redirect loop detected: '{target_path}' already redirects back to '{source_path}'."}
        except Exception:
            pass

        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                if redirect_id:
                    cursor.execute("""
                        UPDATE url_redirects
                        SET source_path = ?, target_path = ?, redirect_code = ?, match_type = ?, description = ?, is_active = ?, updated_at = CURRENT_TIMESTAMP
                        WHERE id = ?
                    """, (source_path, target_path, redirect_code, match_type, description, is_active, redirect_id))
                else:
                    cursor.execute("""
                        INSERT INTO url_redirects (source_path, target_path, redirect_code, match_type, description, is_active)
                        VALUES (?, ?, ?, ?, ?, ?)
                    """, (source_path, target_path, redirect_code, match_type, description, is_active))
                conn.commit()
                saved_id = redirect_id or cursor.lastrowid
                return {"success": True, "id": saved_id, "message": "Redirect rule saved successfully."}
        except sqlite3.IntegrityError:
            return {"success": False, "error": "A redirect rule for this source path already exists."}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def toggle_status(self, redirect_id: int) -> Dict[str, Any]:
        """Toggle active status of a redirect rule."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT is_active FROM url_redirects WHERE id = ?", (redirect_id,))
            row = cursor.fetchone()
            if not row:
                return {"success": False, "error": "Redirect rule not found."}
            new_state = 0 if row["is_active"] else 1
            cursor.execute("UPDATE url_redirects SET is_active = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?", (new_state, redirect_id))
            conn.commit()
            return {"success": True, "is_active": new_state}

    def delete_redirect(self, redirect_id: int) -> bool:
        """Permanently delete a redirect rule."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM url_redirects WHERE id = ?", (redirect_id,))
            conn.commit()
            return cursor.rowcount > 0

    def test_url_resolution(self, test_url: str) -> Dict[str, Any]:
        """Simulate redirect resolution for testing in admin panel."""
        test_url = (test_url or "").strip()
        if not test_url.startswith("/") and not test_url.startswith("http"):
            test_url = "/" + test_url

        resolved = self.match_and_resolve(test_url)
        if resolved:
            target, code, r_id = resolved
            rule = self.get_by_id(r_id)
            return {
                "matched": True,
                "input_url": test_url,
                "target_url": target,
                "status_code": code,
                "rule_name": rule.get("description") or rule.get("source_path") if rule else "",
                "match_type": rule.get("match_type") if rule else "exact"
            }
        return {
            "matched": False,
            "input_url": test_url,
            "message": "No active redirect rule matched this URL. It will be served normally or return 404."
        }

    def get_metrics(self) -> Dict[str, Any]:
        """Retrieve metrics breakdown for Redirects dashboard."""
        all_rules = self.get_all()
        total = len(all_rules)
        active = len([r for r in all_rules if r.get("is_active")])
        total_hits = sum(r.get("hit_count", 0) for r in all_rules)
        p301 = len([r for r in all_rules if r.get("redirect_code") == 301])
        t302 = len([r for r in all_rules if r.get("redirect_code") == 302])
        other_code = total - (p301 + t302)

        return {
            "total_rules": total,
            "active_rules": active,
            "total_hits": total_hits,
            "count_301": p301,
            "count_302": t302,
            "count_other": other_code
        }

    def get_site_urls(self) -> List[Dict[str, str]]:
        """Aggregate all valid website URLs and routes for dropdown selection and autofill."""
        urls = []
        # Core pages
        core_pages = [
            {"path": "/", "name": "Homepage", "type": "Core"},
            {"path": "/all-tools", "name": "All Tools Directory", "type": "Core"},
            {"path": "/pricing", "name": "Pricing & Plans", "type": "Core"},
            {"path": "/about", "name": "About Us", "type": "Core"},
            {"path": "/contact", "name": "Contact Support", "type": "Core"},
            {"path": "/blog", "name": "Blog Index", "type": "Core"},
            {"path": "/privacy", "name": "Privacy Policy", "type": "Legal"},
            {"path": "/terms", "name": "Terms of Service", "type": "Legal"},
            {"path": "/security", "name": "Security & Architecture", "type": "Legal"}
        ]
        urls.extend(core_pages)

        # Categories
        try:
            from backend.services.categories_service import categories_service
            cats = categories_service.get_all()
            for c in cats:
                slug = (c.get("slug") or "").strip().lstrip("/")
                if slug:
                    urls.append({"path": f"/{slug}", "name": f"Category: {c.get('name')}", "type": "Category"})
        except Exception:
            pass

        # Tools
        try:
            tools = database_service.get_all_tools()
            for t in tools:
                slug = (t.get("slug") or "").strip().lstrip("/")
                if slug and t.get("is_active"):
                    urls.append({"path": f"/tool/{slug}", "name": f"Tool: {t.get('name')}", "type": "Tool"})
        except Exception:
            pass

        # Blog Posts
        try:
            from backend.services.blog_service import blog_service
            posts = blog_service.get_all_posts(status="Published")
            for p in posts:
                slug = (p.get("slug") or "").strip().lstrip("/")
                if slug:
                    urls.append({"path": f"/blog/{slug}", "name": f"Blog: {p.get('title')}", "type": "Blog"})
        except Exception:
            pass

        return urls


redirect_service = RedirectService()
