import sqlite3
from typing import List, Dict, Any, Optional

from backend.services.database_service import database_service


class CodeInjectorService:
    def __init__(self, db_service=None):
        self.db = db_service
        self._ensure_table()
        self._seed_default_examples_if_empty()

    def _get_connection(self):
        if self.db:
            return self.db.get_connection()
        return database_service.get_connection()

    def _ensure_table(self):
        """Ensure SQLite table for code injection snippets exists."""
        try:
            with self._get_connection() as conn:
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS code_injections (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        name TEXT NOT NULL,
                        placement TEXT NOT NULL, -- 'head', 'body_start', 'body_end', 'custom_css'
                        target_pages TEXT DEFAULT 'all', -- 'all', 'home_only', 'tools_only', 'blog_only'
                        code_content TEXT NOT NULL,
                        description TEXT DEFAULT '',
                        is_active INTEGER DEFAULT 1,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    );
                """)
                conn.execute("CREATE INDEX IF NOT EXISTS idx_code_injections_placement ON code_injections(placement, is_active);")
                conn.commit()
        except Exception:
            pass

    def _seed_default_examples_if_empty(self):
        """Seed starter helpful presets if table is empty."""
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT COUNT(*) as cnt FROM code_injections")
                if cursor.fetchone()["cnt"] == 0:
                    samples = [
                        (
                            "Google Analytics 4 (GA4)",
                            "head",
                            "all",
                            "<!-- Google tag (gtag.js) sample -->\n<!-- <script async src=\"https://www.googletagmanager.com/gtag/js?id=G-XXXXXXXXXX\"></script>\n<script>\n  window.dataLayer = window.dataLayer || [];\n  function gtag(){dataLayer.push(arguments);}\n  gtag('js', new Date());\n  gtag('config', 'G-XXXXXXXXXX');\n</script> -->",
                            "Universal visitor analytics and traffic tracking tag",
                            0 # Inactive by default until user puts real ID
                        ),
                        (
                            "Custom Global CSS Overrides",
                            "custom_css",
                            "all",
                            "/* Custom global CSS rules applied to public website */\n:root {\n  --tv-custom-glow: rgba(99, 102, 241, 0.15);\n}",
                            "Custom CSS styling injected in <head><style>",
                            1
                        ),
                        (
                            "Live Chat Widget Support Hook",
                            "body_end",
                            "all",
                            "<!-- Live chat script hook (Crisp/Tawk.to/Intercom) -->\n<!-- <script type=\"text/javascript\">\n  console.log('ToolVerse Live Chat hook ready');\n</script> -->",
                            "Customer support live chat widget injected before </body>",
                            0
                        )
                    ]
                    cursor.executemany("""
                        INSERT INTO code_injections (name, placement, target_pages, code_content, description, is_active)
                        VALUES (?, ?, ?, ?, ?, ?)
                    """, samples)
                    conn.commit()
        except Exception:
            pass

    def get_all(self, placement: Optional[str] = None) -> List[Dict[str, Any]]:
        """Retrieve all code injection snippets."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            if placement:
                cursor.execute("SELECT * FROM code_injections WHERE placement = ? ORDER BY id DESC", (placement,))
            else:
                cursor.execute("SELECT * FROM code_injections ORDER BY placement ASC, id DESC")
            return [dict(row) for row in cursor.fetchall()]

    def get_active_injections_for_render(self, current_page_type: str = "all") -> Dict[str, str]:
        """Aggregate all active code snippets grouped by placement for template injection."""
        injections = {
            "head": [],
            "body_start": [],
            "body_end": [],
            "custom_css": []
        }
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT placement, target_pages, code_content FROM code_injections WHERE is_active = 1")
            rows = cursor.fetchall()
            for r in rows:
                target = r["target_pages"]
                placement = r["placement"]
                code = r["code_content"] or ""
                
                # Check target matching
                if target != "all" and current_page_type != "all" and target != current_page_type:
                    continue
                
                if placement in injections:
                    injections[placement].append(code)

        return {
            "head_code": "\n".join(injections["head"]),
            "body_start_code": "\n".join(injections["body_start"]),
            "body_end_code": "\n".join(injections["body_end"]),
            "custom_css_code": "\n".join(injections["custom_css"])
        }

    def get_by_id(self, snippet_id: int) -> Optional[Dict[str, Any]]:
        """Get snippet by ID."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM code_injections WHERE id = ?", (snippet_id,))
            row = cursor.fetchone()
            return dict(row) if row else None

    def save_snippet(self, name: str, placement: str, code_content: str, target_pages: str = "all", description: str = "", snippet_id: Optional[int] = None, is_active: int = 1) -> Dict[str, Any]:
        """Create or update code injection snippet."""
        name = (name or "").strip()
        code_content = code_content or ""
        placement = (placement or "head").strip()
        target_pages = (target_pages or "all").strip()
        description = (description or "").strip()

        if not name:
            return {"success": False, "error": "Snippet name is required."}
        if not code_content.strip():
            return {"success": False, "error": "Code content cannot be empty."}

        with self._get_connection() as conn:
            cursor = conn.cursor()
            if snippet_id:
                cursor.execute("""
                    UPDATE code_injections
                    SET name = ?, placement = ?, target_pages = ?, code_content = ?, description = ?, is_active = ?, updated_at = CURRENT_TIMESTAMP
                    WHERE id = ?
                """, (name, placement, target_pages, code_content, description, is_active, snippet_id))
            else:
                cursor.execute("""
                    INSERT INTO code_injections (name, placement, target_pages, code_content, description, is_active)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (name, placement, target_pages, code_content, description, is_active))
            conn.commit()
            saved_id = snippet_id or cursor.lastrowid
            return {"success": True, "id": saved_id, "message": "Code injection snippet saved successfully."}

    def toggle_status(self, snippet_id: int) -> Dict[str, Any]:
        """Toggle snippet active status."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT is_active FROM code_injections WHERE id = ?", (snippet_id,))
            row = cursor.fetchone()
            if not row:
                return {"success": False, "error": "Snippet not found."}
            new_state = 0 if row["is_active"] else 1
            cursor.execute("UPDATE code_injections SET is_active = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?", (new_state, snippet_id))
            conn.commit()
            return {"success": True, "is_active": new_state}

    def delete_snippet(self, snippet_id: int) -> bool:
        """Delete code injection snippet."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM code_injections WHERE id = ?", (snippet_id,))
            conn.commit()
            return cursor.rowcount > 0

    def get_metrics(self) -> Dict[str, Any]:
        """Retrieve metrics breakdown for Code Injector dashboard."""
        all_snippets = self.get_all()
        total = len(all_snippets)
        active = len([s for s in all_snippets if s.get("is_active")])
        head_count = len([s for s in all_snippets if s.get("placement") == "head"])
        body_start_count = len([s for s in all_snippets if s.get("placement") == "body_start"])
        body_end_count = len([s for s in all_snippets if s.get("placement") == "body_end"])
        css_count = len([s for s in all_snippets if s.get("placement") == "custom_css"])

        return {
            "total_snippets": total,
            "active_snippets": active,
            "head_count": head_count,
            "body_start_count": body_start_count,
            "body_end_count": body_end_count,
            "css_count": css_count
        }


code_injector_service = CodeInjectorService()
