import sqlite3
import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional

DB_PATH = Path(__file__).resolve().parent.parent / "database" / "app.db"

class MenuService:
    """
    Manages navigation menus for the ToolVerse platform.
    Supports Header Navbar, Footer Quick Links, and Footer Legal & Support Menus.
    """

    def __init__(self, db_path: Path = DB_PATH):
        self.db_path = db_path
        self.init_db()

    def get_connection(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode=WAL")
        return conn

    def init_db(self):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS menus (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    url TEXT NOT NULL,
                    icon TEXT DEFAULT 'link',
                    target TEXT DEFAULT '_self',
                    placement TEXT DEFAULT 'header',
                    sort_order INTEGER DEFAULT 0,
                    is_active INTEGER DEFAULT 1,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            conn.commit()

        self.ensure_default_seeds()

    def ensure_default_seeds(self):
        """Seed default platform menus if the menus table is empty."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM menus")
            count = cursor.fetchone()[0]
            if count == 0:
                self.seed_real_production_menus(conn=conn)

    def seed_real_production_menus(self, force: bool = False, conn: Optional[sqlite3.Connection] = None):
        """Seed 100% authentic, production-grade navigation routes with zero placeholder data."""
        real_menus = [
            # --- HEADER MAIN NAVBAR (Top Navigation Routes) ---
            {"title": "All Tools", "url": "/all-tools", "icon": "apps", "target": "_self", "placement": "header", "sort_order": 1, "is_active": 1},
            {"title": "Categories", "url": "#categories", "icon": "category", "target": "_self", "placement": "header", "sort_order": 2, "is_active": 1},
            {"title": "Pricing & Plans", "url": "/pricing", "icon": "payments", "target": "_self", "placement": "header", "sort_order": 3, "is_active": 1},
            {"title": "Blog & Guides", "url": "/blog", "icon": "article", "target": "_self", "placement": "header", "sort_order": 4, "is_active": 1},
            {"title": "About Us", "url": "/about", "icon": "info", "target": "_self", "placement": "header", "sort_order": 5, "is_active": 1},
            {"title": "Contact", "url": "/contact", "icon": "mail", "target": "_self", "placement": "header", "sort_order": 6, "is_active": 1},

            # --- FOOTER QUICK LINKS (Real Tool Suites & High-Traffic Tools) ---
            {"title": "Image Master Studio", "url": "/all-tools?category=Image Editing Tools", "icon": "photo_library", "target": "_self", "placement": "footer_quick", "sort_order": 1, "is_active": 1},
            {"title": "Developer Code Utilities", "url": "/all-tools?category=Development Tools", "icon": "code", "target": "_self", "placement": "footer_quick", "sort_order": 2, "is_active": 1},
            {"title": "SEO & Webmaster Tools", "url": "/all-tools?category=Toolsmeta Tags Tools", "icon": "travel_explore", "target": "_self", "placement": "footer_quick", "sort_order": 3, "is_active": 1},
            {"title": "Online Calculators", "url": "/all-tools?category=Online Calculators", "icon": "calculate", "target": "_self", "placement": "footer_quick", "sort_order": 4, "is_active": 1},
            {"title": "Image Compressor", "url": "/tool/image-compressor", "icon": "compress", "target": "_self", "placement": "footer_quick", "sort_order": 5, "is_active": 1},
            {"title": "Age Calculator", "url": "/tool/age-calculator", "icon": "cake", "target": "_self", "placement": "footer_quick", "sort_order": 6, "is_active": 1},
            {"title": "AVIF to JPG Converter", "url": "/tool/avif-to-jpg", "icon": "transform", "target": "_self", "placement": "footer_quick", "sort_order": 7, "is_active": 1},

            # --- FOOTER LEGAL & POLICIES (Real Trust, Security & Compliance Links) ---
            {"title": "Privacy Policy", "url": "/privacy", "icon": "policy", "target": "_self", "placement": "footer_legal", "sort_order": 1, "is_active": 1},
            {"title": "Terms of Service", "url": "/terms", "icon": "gavel", "target": "_self", "placement": "footer_legal", "sort_order": 2, "is_active": 1},
            {"title": "Subscription Pricing", "url": "/pricing", "icon": "payments", "target": "_self", "placement": "footer_legal", "sort_order": 3, "is_active": 1},
            {"title": "Contact Support", "url": "/contact", "icon": "support_agent", "target": "_self", "placement": "footer_legal", "sort_order": 4, "is_active": 1}
        ]

        if conn is not None:
            if force:
                conn.execute("DELETE FROM menus")
            for m in real_menus:
                conn.execute("""
                    INSERT INTO menus (title, url, icon, target, placement, sort_order, is_active)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (m["title"], m["url"], m["icon"], m["target"], m["placement"], m["sort_order"], m["is_active"]))
            conn.commit()
        else:
            with self.get_connection() as connection:
                if force:
                    connection.execute("DELETE FROM menus")
                for m in real_menus:
                    connection.execute("""
                        INSERT INTO menus (title, url, icon, target, placement, sort_order, is_active)
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                    """, (m["title"], m["url"], m["icon"], m["target"], m["placement"], m["sort_order"], m["is_active"]))
                connection.commit()

    def get_all_menus(self, placement: Optional[str] = None, only_active: bool = False) -> List[Dict[str, Any]]:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            query = "SELECT * FROM menus WHERE 1=1"
            params = []
            if placement and placement.lower() != "all":
                query += " AND LOWER(placement) = LOWER(?)"
                params.append(placement)
            if only_active:
                query += " AND is_active = 1"
            query += " ORDER BY placement ASC, sort_order ASC, id ASC"
            cursor.execute(query, tuple(params))
            return [dict(row) for row in cursor.fetchall()]

    def get_menus_by_placement(self, placement: str, only_active: bool = True) -> List[Dict[str, Any]]:
        return self.get_all_menus(placement=placement, only_active=only_active)

    def get_menu_by_id(self, menu_id: int) -> Optional[Dict[str, Any]]:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM menus WHERE id = ?", (menu_id,))
            row = cursor.fetchone()
            return dict(row) if row else None

    def save_menu_item(self, data: Dict[str, Any]) -> Dict[str, Any]:
        menu_id = data.get("id")
        title = (data.get("title") or "").strip()
        url = (data.get("url") or "").strip()
        icon = (data.get("icon") or "link").strip()
        target = data.get("target") or "_self"
        placement = data.get("placement") or "header"
        sort_order = data.get("sort_order")
        is_active = 1 if str(data.get("is_active", 1)).lower() in ("1", "true", "yes", "active") else 0

        if not title or not url:
            return {"success": False, "error": "Menu Title and Target URL are required."}

        with self.get_connection() as conn:
            cursor = conn.cursor()
            if menu_id:
                cursor.execute("""
                    UPDATE menus 
                    SET title = ?, url = ?, icon = ?, target = ?, placement = ?, is_active = ?, updated_at = CURRENT_TIMESTAMP
                    WHERE id = ?
                """, (title, url, icon, target, placement, is_active, int(menu_id)))
                conn.commit()
                return {"success": True, "message": "Menu item updated successfully", "id": menu_id}
            else:
                if sort_order is None:
                    cursor.execute("SELECT COALESCE(MAX(sort_order), 0) + 1 FROM menus WHERE placement = ?", (placement,))
                    sort_order = cursor.fetchone()[0]

                cursor.execute("""
                    INSERT INTO menus (title, url, icon, target, placement, sort_order, is_active)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (title, url, icon, target, placement, sort_order, is_active))
                conn.commit()
                return {"success": True, "message": "Menu item created successfully", "id": cursor.lastrowid}

    def reorder_menus(self, placement: str, ordered_ids: List[int]) -> bool:
        if not ordered_ids:
            return False
        with self.get_connection() as conn:
            cursor = conn.cursor()
            for idx, m_id in enumerate(ordered_ids, start=1):
                cursor.execute("UPDATE menus SET sort_order = ? WHERE id = ?", (idx, int(m_id)))
            conn.commit()
            return True

    def toggle_menu_status(self, menu_id: int, is_active: Optional[int] = None) -> bool:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            if is_active is None:
                cursor.execute("UPDATE menus SET is_active = CASE WHEN is_active = 1 THEN 0 ELSE 1 END WHERE id = ?", (menu_id,))
            else:
                cursor.execute("UPDATE menus SET is_active = ? WHERE id = ?", (1 if is_active else 0, menu_id))
            conn.commit()
            return cursor.rowcount > 0

    def delete_menu_item(self, menu_id: int) -> bool:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM menus WHERE id = ?", (menu_id,))
            conn.commit()
            return cursor.rowcount > 0

    def reset_default_menus(self) -> bool:
        self.seed_real_production_menus(force=True)
        return True

    def get_menu_metrics(self) -> Dict[str, int]:
        all_m = self.get_all_menus()
        header_active = len([m for m in all_m if m.get("placement") == "header" and m.get("is_active") == 1])
        footer_active = len([m for m in all_m if m.get("placement") in ("footer_quick", "footer_legal") and m.get("is_active") == 1])
        hidden_items = len([m for m in all_m if m.get("is_active") == 0])
        return {
            "total_items": len(all_m),
            "active_items": header_active + footer_active,
            "header_active": header_active,
            "footer_active": footer_active,
            "hidden_items": hidden_items
        }


# Singleton Instance
menu_service = MenuService()
