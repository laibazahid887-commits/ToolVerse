import sqlite3
import datetime
from pathlib import Path
from typing import List, Optional, Dict, Any, Tuple

from backend.config.settings import Config
from backend.models.tool_record import ToolRecord




class DatabaseService:
    def __init__(self, db_path: Optional[Path] = None):
        self.db_path = db_path or Config.DATABASE_PATH
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.init_db()

    def get_connection(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        return conn

    def init_db(self):
        """Initialize database schema if not already existing."""
        if Config.SCHEMA_PATH.exists():
            with open(Config.SCHEMA_PATH, "r", encoding="utf-8") as f:
                schema = f.read()
            with self.get_connection() as conn:
                conn.executescript(schema)
                conn.commit()
        self.migrate_tool_seo_tables()
        self.migrate_contact_messages_table()

    # --- TOOLS DISCOVERY & CRUD ---

    def sync_tool_from_discovery(self, tool_config: Dict[str, Any], folder_path: str, error_msg: Optional[str] = None):
        """Insert or update discovered tool record while preserving user-toggled active/visible states."""
        tool_id = tool_config.get("id")
        if not tool_id:
            return

        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT is_active, is_visible, name, description, category, icon FROM tools WHERE id = ?", (tool_id,))
            row = cursor.fetchone()

            if row is None:
                # Fresh insert
                cursor.execute("""
                    INSERT INTO tools (
                        id, slug, name, description, category, icon, version,
                        is_active, is_visible, runtime, avg_speed_ms, execution_count,
                        folder_path, error_message, price_type, price, price_period
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    tool_id,
                    tool_config.get("slug", tool_id),
                    tool_config.get("name", tool_id),
                    tool_config.get("description", ""),
                    tool_config.get("category", "General"),
                    tool_config.get("icon", "build"),
                    tool_config.get("version", "1.0.0"),
                    1 if tool_config.get("active", True) else 0,
                    1 if tool_config.get("visible", True) else 0,
                    tool_config.get("runtime", "Python Native"),
                    float(tool_config.get("avg_speed_ms", 18.5)),
                    int(tool_config.get("execution_count", 0)),
                    folder_path,
                    error_msg,
                    tool_config.get("price_type", "Free"),
                    tool_config.get("price", "$0"),
                    tool_config.get("price_period", "free")
                ))
            else:
                # Update metadata, pricing & error status
                cursor.execute("""
                    UPDATE tools SET
                        name = ?,
                        category = ?,
                        icon = ?,
                        description = ?,
                        version = ?,
                        runtime = ?,
                        folder_path = ?,
                        error_message = ?,
                        price_type = ?,
                        price = ?,
                        price_period = ?,
                        execution_count = CASE WHEN execution_count = 0 THEN ? ELSE execution_count END,
                        avg_speed_ms = CASE WHEN avg_speed_ms = 0.0 THEN ? ELSE avg_speed_ms END,
                        updated_at = CURRENT_TIMESTAMP
                    WHERE id = ?
                """, (
                    tool_config.get("name", tool_id),
                    tool_config.get("category", "General"),
                    tool_config.get("icon", "build"),
                    tool_config.get("description", ""),
                    tool_config.get("version", "1.0.0"),
                    tool_config.get("runtime", "Python Native"),
                    folder_path,
                    error_msg,
                    tool_config.get("price_type", "Free"),
                    tool_config.get("price", "$0"),
                    tool_config.get("price_period", "free"),
                    int(tool_config.get("execution_count", 0)),
                    float(tool_config.get("avg_speed_ms", 18.5)),
                    tool_id
                ))
            conn.commit()

    def prune_missing_tools(self, active_tool_ids: List[str]) -> int:
        """Remove tools from database that no longer exist on disk."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            if not active_tool_ids:
                cursor.execute("DELETE FROM tools")
                pruned = cursor.rowcount
            else:
                placeholders = ",".join(["?"] * len(active_tool_ids))
                cursor.execute(f"DELETE FROM tools WHERE id NOT IN ({placeholders})", active_tool_ids)
                pruned = cursor.rowcount
            conn.commit()
            return pruned

    def prune_empty_categories(self, active_category_names: List[str]) -> int:
        """Remove categories from database that no longer exist on disk or have active tools."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            if not active_category_names:
                cursor.execute("DELETE FROM categories")
                pruned = cursor.rowcount
            else:
                placeholders = ",".join(["?"] * len(active_category_names))
                cursor.execute(f"DELETE FROM categories WHERE name NOT IN ({placeholders})", active_category_names)
                pruned = cursor.rowcount
            conn.commit()
            return pruned

    def get_all_tools(self, category: Optional[str] = None, search: Optional[str] = None, only_active: bool = False) -> List[Dict[str, Any]]:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            query = "SELECT * FROM tools WHERE 1=1"
            params = []

            if only_active:
                query += " AND is_active = 1 AND is_visible = 1"

            if category and category != "all":
                query += " AND LOWER(category) = LOWER(?)"
                params.append(category)

            if search:
                query += " AND (LOWER(name) LIKE ? OR LOWER(slug) LIKE ? OR LOWER(category) LIKE ?)"
                like_str = f"%{search.lower()}%"
                params.extend([like_str, like_str, like_str])

            query += " ORDER BY name ASC"
            cursor.execute(query, params)
            rows = cursor.fetchall()

            result = []
            for r in rows:
                record = ToolRecord(
                    id=r["id"],
                    slug=r["slug"],
                    name=r["name"],
                    description=r["description"] or "",
                    category=r["category"],
                    icon=r["icon"] or "build",
                    version=r["version"] or "1.0.0",
                    is_active=bool(r["is_active"]),
                    is_visible=bool(r["is_visible"]),
                    runtime=r["runtime"] or "Python Native",
                    avg_speed_ms=r["avg_speed_ms"] or 0.0,
                    execution_count=r["execution_count"] or 0,
                    folder_path=r["folder_path"],
                    error_message=r["error_message"],
                    price_type=r["price_type"] if "price_type" in r.keys() and r["price_type"] else "Free",
                    price=r["price"] if "price" in r.keys() and r["price"] else "$0",
                    price_period=r["price_period"] if "price_period" in r.keys() and r["price_period"] else "free",
                    price_features=r["price_features"] if "price_features" in r.keys() and r["price_features"] else "Instant client execution, Unlimited runs",
                    is_featured=r["is_featured"] if "is_featured" in r.keys() and r["is_featured"] else 0,
                    seo_title=r["seo_title"] if "seo_title" in r.keys() else None,
                    meta_description=r["meta_description"] if "meta_description" in r.keys() else None,
                    meta_keywords=r["meta_keywords"] if "meta_keywords" in r.keys() else None
                )
                result.append(record.to_dict())
            return result

    def get_tool_by_id_or_slug(self, identifier: str) -> Optional[Dict[str, Any]]:
        if not identifier:
            return None
        clean_id = str(identifier).split("?")[0].split("#")[0].rstrip("/").strip()
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT * FROM tools WHERE id = ? OR slug = ? OR id = ? OR slug = ?", 
                (clean_id, clean_id, clean_id.replace("-", "_"), clean_id.replace("_", "-"))
            )
            r = cursor.fetchone()
            if not r:
                return None
            return ToolRecord(
                id=r["id"],
                slug=r["slug"],
                name=r["name"],
                description=r["description"] or "",
                category=r["category"],
                icon=r["icon"] or "build",
                version=r["version"] or "1.0.0",
                is_active=bool(r["is_active"]),
                is_visible=bool(r["is_visible"]),
                runtime=r["runtime"] or "Python Native",
                avg_speed_ms=r["avg_speed_ms"] or 0.0,
                execution_count=r["execution_count"] or 0,
                folder_path=r["folder_path"],
                error_message=r["error_message"],
                price_type=r["price_type"] if "price_type" in r.keys() and r["price_type"] else "Free",
                price=r["price"] if "price" in r.keys() and r["price"] else "$0",
                price_period=r["price_period"] if "price_period" in r.keys() and r["price_period"] else "free",
                price_features=r["price_features"] if "price_features" in r.keys() and r["price_features"] else "Instant client execution, Unlimited runs",
                is_featured=r["is_featured"] if "is_featured" in r.keys() and r["is_featured"] else 0,
                seo_title=r["seo_title"] if "seo_title" in r.keys() else None,
                meta_description=r["meta_description"] if "meta_description" in r.keys() else None,
                meta_keywords=r["meta_keywords"] if "meta_keywords" in r.keys() else None
            ).to_dict()

    def update_tool_pricing(
        self,
        tool_id: str,
        price_type: str = "Free",
        price: str = "$0",
        price_period: str = "free",
        price_features: str = "",
        is_featured: bool = False
    ) -> bool:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE tools SET
                    price_type = ?,
                    price = ?,
                    price_period = ?,
                    price_features = ?,
                    is_featured = ?,
                    updated_at = CURRENT_TIMESTAMP
                WHERE id = ? OR slug = ?
            """, (
                price_type,
                price,
                price_period,
                price_features,
                1 if is_featured else 0,
                tool_id,
                tool_id
            ))
            conn.commit()
            return cursor.rowcount > 0

    def set_tool_active_status(self, tool_id: str, is_active: bool) -> bool:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("UPDATE tools SET is_active = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ? OR slug = ?", (1 if is_active else 0, tool_id, tool_id))
            conn.commit()
            return cursor.rowcount > 0

    def set_tool_visible_status(self, tool_id: str, is_visible: bool) -> bool:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("UPDATE tools SET is_visible = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ? OR slug = ?", (1 if is_visible else 0, tool_id, tool_id))
            conn.commit()
            return cursor.rowcount > 0

    def update_tool_info(self, tool_id: str, data: Dict[str, Any]) -> bool:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE tools SET
                    name = COALESCE(?, name),
                    description = COALESCE(?, description),
                    category = COALESCE(?, category),
                    icon = COALESCE(?, icon),
                    updated_at = CURRENT_TIMESTAMP
                WHERE id = ? OR slug = ?
            """, (
                data.get("name"),
                data.get("description"),
                data.get("category"),
                data.get("icon"),
                tool_id,
                tool_id
            ))
            conn.commit()
            return cursor.rowcount > 0

    def record_run(self, tool_id: str, duration_ms: float, status: str = "success", error_msg: Optional[str] = None):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO tool_runs (tool_id, execution_time_ms, status, error_message)
                VALUES (?, ?, ?, ?)
            """, (tool_id, duration_ms, status, error_msg))
            cursor.execute("""
                UPDATE tools SET
                    execution_count = execution_count + 1,
                    avg_speed_ms = ROUND(((avg_speed_ms * execution_count) + ?) / (execution_count + 1), 3)
                WHERE id = ? OR slug = ?
            """, (duration_ms, tool_id, tool_id))
            conn.commit()

    def log_tool_run(self, tool_id: str, execution_time_ms: float, success: bool = True, error_message: Optional[str] = None, client_ip: Optional[str] = None, user_agent: Optional[str] = None):
        status = "success" if success else "error"
        self.record_run(tool_id, execution_time_ms, status=status, error_msg=error_message)

    # --- CATEGORIES (PERSISTENT SQLITE) ---

    def get_all_categories(self) -> List[Dict[str, Any]]:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM categories ORDER BY id ASC")
            return [dict(r) for r in cursor.fetchall()]

    def insert_category(self, name: str, slug: str, icon: str = "folder", description: str = "", status: str = "Active", show_in_nav: bool = True) -> Dict[str, Any]:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO categories (name, slug, icon, description, status, show_in_nav)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (name, slug, icon, description, status, 1 if show_in_nav else 0))
            conn.commit()
            cat_id = cursor.lastrowid
            cursor.execute("SELECT * FROM categories WHERE id = ?", (cat_id,))
            return dict(cursor.fetchone())

    def update_category(self, cat_id: int, data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM categories WHERE id = ?", (cat_id,))
            old_cat = cursor.fetchone()
            if not old_cat:
                return None
            old_name = old_cat["name"]

            name = data.get("name", old_name).strip() if data.get("name") else old_name
            slug = data.get("slug", old_cat["slug"]).strip() if data.get("slug") else old_cat["slug"]
            icon = data.get("icon", old_cat["icon"]).strip() if data.get("icon") else old_cat["icon"]
            desc = data.get("description", old_cat["description"]) if "description" in data else old_cat["description"]
            status = data.get("status", old_cat["status"]) if "status" in data else old_cat["status"]
            
            show_in_nav = old_cat["show_in_nav"]
            if "show_in_nav" in data:
                show_in_nav = 1 if data["show_in_nav"] in (True, 1, "1", "true") else 0

            cursor.execute("""
                UPDATE categories SET
                    name = ?,
                    slug = ?,
                    icon = ?,
                    description = ?,
                    status = ?,
                    show_in_nav = ?
                WHERE id = ?
            """, (name, slug, icon, desc, status, show_in_nav, cat_id))

            # If category name was renamed, keep tools synchronized
            if name and old_name and name.lower() != old_name.lower():
                cursor.execute("UPDATE tools SET category = ? WHERE LOWER(category) = LOWER(?)", (name, old_name))

            conn.commit()
            cursor.execute("SELECT * FROM categories WHERE id = ?", (cat_id,))
            r = cursor.fetchone()
            return dict(r) if r else None

    def delete_category(self, cat_id: int) -> bool:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT name FROM categories WHERE id = ?", (cat_id,))
            r = cursor.fetchone()
            if not r:
                return False
            cat_name = r["name"]
            cursor.execute("DELETE FROM categories WHERE id = ?", (cat_id,))
            # Reassign any tools in this category to General
            cursor.execute("UPDATE tools SET category = 'General' WHERE category = ?", (cat_name,))
            conn.commit()
            return True

    def toggle_category_nav(self, cat_id: int, show_in_nav: bool) -> Optional[Dict[str, Any]]:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("UPDATE categories SET show_in_nav = ? WHERE id = ?", (1 if show_in_nav else 0, cat_id))
            conn.commit()
            cursor.execute("SELECT * FROM categories WHERE id = ?", (cat_id,))
            r = cursor.fetchone()
            return dict(r) if r else None

    # --- USER MANAGEMENT & TELEMETRY ---

    def migrate_user_tables(self):
        """Ensure users table has all modern columns and auxiliary tables exist."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            # 1. Check user table columns
            cursor.execute("PRAGMA table_info(users)")
            existing_cols = [row["name"] for row in cursor.fetchall()]

            if "plan" not in existing_cols:
                try: cursor.execute("ALTER TABLE users ADD COLUMN plan TEXT DEFAULT 'Free'")
                except Exception: pass
            if "daily_limit" not in existing_cols:
                try: cursor.execute("ALTER TABLE users ADD COLUMN daily_limit INTEGER DEFAULT 5")
                except Exception: pass
            if "status" not in existing_cols:
                try: cursor.execute("ALTER TABLE users ADD COLUMN status TEXT DEFAULT 'Active'")
                except Exception: pass
            if "subscription_status" not in existing_cols:
                try: cursor.execute("ALTER TABLE users ADD COLUMN subscription_status TEXT DEFAULT 'active'")
                except Exception: pass
            if "plan_expiry" not in existing_cols:
                try: cursor.execute("ALTER TABLE users ADD COLUMN plan_expiry TEXT DEFAULT NULL")
                except Exception: pass
            if "plan_source" not in existing_cols:
                try: cursor.execute("ALTER TABLE users ADD COLUMN plan_source TEXT DEFAULT 'default'")
                except Exception: pass
            if "admin_notes" not in existing_cols:
                try: cursor.execute("ALTER TABLE users ADD COLUMN admin_notes TEXT DEFAULT ''")
                except Exception: pass

            # 2. Auxiliary tables for usage and favorites
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS user_tool_usage (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    tool_id TEXT NOT NULL,
                    run_date TEXT NOT NULL,
                    count INTEGER DEFAULT 1,
                    FOREIGN KEY(user_id) REFERENCES users(id)
                )
            """)

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS user_favorites (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    tool_id TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    UNIQUE(user_id, tool_id),
                    FOREIGN KEY(user_id) REFERENCES users(id)
                )
            """)
            conn.commit()

        self.ensure_default_admin()

    def ensure_default_admin(self):
        """Ensure at least one admin account exists for management access."""
        import os
        import secrets
        from werkzeug.security import generate_password_hash
        admin_email = os.getenv("ADMIN_EMAIL", "admin@toolverse.com").strip().lower()
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id, role FROM users WHERE LOWER(email) = ?", (admin_email,))
            admin = cursor.fetchone()
            if not admin:
                initial_password = os.getenv("ADMIN_PASSWORD") or secrets.token_urlsafe(16)
                if not os.getenv("ADMIN_PASSWORD"):
                    print(f"[ToolVerse Init] Created initial admin '{admin_email}' with generated password (set ADMIN_PASSWORD in .env to override).")
                cursor.execute("""
                    INSERT INTO users (name, email, password_hash, role, plan, daily_limit, status)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (
                    "ToolVerse Admin",
                    admin_email,
                    generate_password_hash(initial_password),
                    "admin",
                    "Pro",
                    999999,
                    "Active"
                ))
                conn.commit()
            elif admin["role"] != "admin":
                cursor.execute("UPDATE users SET role = 'admin', plan = 'Pro', daily_limit = 999999 WHERE id = ?", (admin["id"],))
                conn.commit()

    def get_all_users_with_usage(self, search: str = "", plan_filter: str = "all", status_filter: str = "all") -> List[Dict[str, Any]]:
        """Retrieve all users enriched with live today usage, lifetime runs, and plan information."""
        self.migrate_user_tables()
        today_str = datetime.date.today().isoformat()
        with self.get_connection() as conn:
            cursor = conn.cursor()
            query = "SELECT * FROM users WHERE 1=1"
            params = []

            if search:
                query += " AND (LOWER(name) LIKE ? OR LOWER(email) LIKE ?)"
                params.extend([f"%{search.lower()}%", f"%{search.lower()}%"])

            if plan_filter and plan_filter != "all":
                pf = plan_filter.lower()
                if pf == "admin":
                    query += " AND LOWER(role) = 'admin'"
                elif pf == "free":
                    query += " AND (LOWER(plan) LIKE '%free%' OR LOWER(plan) = 'starter' OR plan IS NULL)"
                elif pf == "plus":
                    query += " AND LOWER(plan) LIKE '%plus%'"
                elif pf == "pro":
                    query += " AND LOWER(plan) LIKE '%pro%'"
                else:
                    query += " AND (LOWER(plan) = ? OR LOWER(plan) LIKE ?)"
                    params.extend([pf, f"%{pf}%"])

            if status_filter and status_filter != "all":
                sf = status_filter.lower()
                query += " AND (LOWER(status) = ? OR LOWER(COALESCE(subscription_status, '')) = ?)"
                params.extend([sf, sf])

            query += " ORDER BY id DESC"
            cursor.execute(query, params)
            users_raw = [dict(r) for r in cursor.fetchall()]

            enriched = []
            for u in users_raw:
                uid = u["id"]
                # Today usage
                cursor.execute("SELECT COALESCE(SUM(count), 0) FROM user_tool_usage WHERE user_id = ? AND run_date = ?", (uid, today_str))
                today_count = cursor.fetchone()[0] or 0

                # Lifetime runs
                cursor.execute("SELECT COALESCE(SUM(count), 0) FROM user_tool_usage WHERE user_id = ?", (uid,))
                total_runs = cursor.fetchone()[0] or 0

                u_dict = {
                    "id": uid,
                    "name": u.get("name", "User"),
                    "email": u.get("email", ""),
                    "role": u.get("role", "user"),
                    "plan": u.get("plan", "Free"),
                    "daily_limit": u.get("daily_limit", 5),
                    "status": u.get("status", "Active"),
                    "subscription_status": u.get("subscription_status") or "active",
                    "plan_expiry": u.get("plan_expiry"),
                    "plan_source": u.get("plan_source") or "default",
                    "admin_notes": u.get("admin_notes") or "",
                    "avatar_url": u.get("avatar_url", ""),
                    "created_at": str(u.get("created_at", ""))[:10],
                    "last_login": str(u.get("last_login", ""))[:16],
                    "today_usage": today_count,
                    "total_runs": total_runs
                }
                enriched.append(u_dict)

            return enriched

    def update_user_plan(
        self,
        user_id: int,
        plan: str,
        daily_limit: Optional[int] = None,
        subscription_status: str = "active",
        plan_expiry: Optional[str] = None,
        plan_source: str = "manual_admin",
        admin_notes: str = ""
    ) -> bool:
        self.migrate_user_tables()
        plan_obj = self.get_plan_by_id(plan)
        if plan_obj:
            plan_name = plan_obj.get("name", plan)
            if daily_limit is None or daily_limit <= 0:
                daily_limit = int(plan_obj.get("daily_limit", 10))
        else:
            plan_name = plan
            if daily_limit is None or daily_limit <= 0:
                p_lower = plan.lower()
                if "pro" in p_lower:
                    daily_limit = 1000
                elif "plus" in p_lower:
                    daily_limit = 150
                else:
                    daily_limit = 10

        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE users 
                SET plan = ?, daily_limit = ?, subscription_status = ?, plan_expiry = ?, plan_source = ?, admin_notes = ? 
                WHERE id = ?
            """, (plan_name, daily_limit, subscription_status, plan_expiry, plan_source, admin_notes, user_id))
            conn.commit()
            return cursor.rowcount > 0

    def update_user_status(self, user_id: int, status: str) -> bool:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("UPDATE users SET status = ? WHERE id = ?", (status, user_id))
            conn.commit()
            return cursor.rowcount > 0

    def update_user_role(self, user_id: int, role: str) -> bool:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("UPDATE users SET role = ? WHERE id = ?", (role, user_id))
            conn.commit()
            return cursor.rowcount > 0

    def get_user_delete_preview(self, user_id: int, admin_user_id: Optional[int] = None) -> Tuple[bool, str, Optional[Dict[str, Any]]]:
        """
        Inspects user account and database relationships prior to deletion.
        Determines financial order impact, revenue preservation requirements, and administrative safeguards.
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()
            user = cursor.execute("SELECT id, name, email, role, status, plan, created_at FROM users WHERE id = ?", (user_id,)).fetchone()
            if not user:
                return False, "Customer account not found.", None

            is_self = (admin_user_id is not None and int(user_id) == int(admin_user_id))
            is_admin = ((user["role"] or "").lower() == "admin")
            is_primary_admin = (int(user_id) == 6 or user["email"] == "admin@toolverse.com")

            can_delete = True
            prevention_reason = None

            if is_self:
                can_delete = False
                prevention_reason = "You cannot delete your own currently logged-in administrator account."
            elif is_admin:
                can_delete = False
                prevention_reason = "Administrator accounts are protected. Demote to standard user role before deletion."
            elif is_primary_admin:
                can_delete = False
                prevention_reason = "The primary system administrator account cannot be deleted."

            # Query subscription orders and financial data
            cursor.execute(
                "SELECT id, order_code, plan, amount, currency, status, created_at, transaction_id "
                "FROM subscription_orders WHERE user_id = ? ORDER BY id DESC",
                (user_id,)
            )
            orders = [dict(r) for r in cursor.fetchall()]
            orders_count = len(orders)
            orders_total = sum([float(o.get("amount") or 0.0) for o in orders])

            # Query usage and favorites
            cursor.execute("SELECT COUNT(*) FROM user_tool_usage WHERE user_id = ?", (user_id,))
            usage_records_count = cursor.fetchone()[0]

            cursor.execute("SELECT COUNT(*) FROM user_favorites WHERE user_id = ?", (user_id,))
            favorites_count = cursor.fetchone()[0]

            if orders_count > 0:
                mode = "safe_deactivate_anonymize"
                mode_title = "Safe Deactivation & Financial Anonymization"
                mode_desc = (
                    f"Customer has {orders_count} subscription order(s) totaling ${orders_total:.2f}. "
                    "To preserve tax records, audit history, and financial integrity, orders and payment proof will NOT be deleted. "
                    "The customer account will be safely deactivated, login credentials scrambled, and personal identifiable info anonymized."
                )
            else:
                mode = "hard_delete"
                mode_title = "Permanent Account Deletion"
                mode_desc = (
                    "Customer has 0 financial order records. "
                    "Account profile, favorites, and usage data will be permanently removed."
                )

            preview = {
                "user_id": user["id"],
                "name": user["name"],
                "email": user["email"],
                "role": user["role"],
                "status": user["status"] or "Active",
                "plan": user["plan"] or "Free",
                "created_at": user["created_at"],
                "can_delete": can_delete,
                "prevention_reason": prevention_reason,
                "orders_count": orders_count,
                "orders_total": round(orders_total, 2),
                "orders_preview": orders[:5],
                "usage_records_count": usage_records_count,
                "favorites_count": favorites_count,
                "mode": mode,
                "mode_title": mode_title,
                "mode_desc": mode_desc
            }

            return True, "User delete preview generated successfully.", preview

    def safe_delete_or_deactivate_user(
        self,
        user_id: int,
        admin_user_id: Optional[int] = None,
        admin_email: Optional[str] = None,
        client_ip: str = "127.0.0.1"
    ) -> Tuple[bool, str, Dict[str, Any]]:
        """
        Safely deletes or deactivates a user account using database transactions:
        - Protects currently logged in admin and admin roles from deletion.
        - If user has financial orders (>0), performs safe deactivation and anonymization:
          preserves all subscription_orders, receipts, and amounts intact, disables login credentials,
          anonymizes email/name, cancels plan, and logs an audit trail.
        - If user has 0 financial orders, performs clean permanent removal.
        """
        if admin_user_id is not None and int(user_id) == int(admin_user_id):
            return False, "Cannot delete currently logged-in administrator account.", {}

        with self.get_connection() as conn:
            try:
                cursor = conn.cursor()
                cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))
                user = cursor.fetchone()
                if not user:
                    return False, "Customer account not found.", {}

                user_dict = dict(user)
                if (user_dict.get("role") or "").lower() == "admin":
                    return False, "Administrator accounts are protected and cannot be deleted through customer management.", {}

                if int(user_id) == 6 or user_dict.get("email") == "admin@toolverse.com":
                    return False, "Primary system administrator account cannot be deleted.", {}

                # Check financial orders
                cursor.execute(
                    "SELECT COUNT(*), COALESCE(SUM(amount), 0.0) FROM subscription_orders WHERE user_id = ?",
                    (user_id,)
                )
                orders_count, orders_total = cursor.fetchone()

                now_ts = datetime.datetime.now()
                now_str = now_ts.strftime("%Y-%m-%d %H:%M:%S")

                if orders_count > 0:
                    # SAFE DEACTIVATION & ANONYMIZATION
                    # 1. Clean up transient usage and favorites
                    cursor.execute("DELETE FROM user_favorites WHERE user_id = ?", (user_id,))
                    cursor.execute("DELETE FROM user_tool_usage WHERE user_id = ?", (user_id,))
                    cursor.execute("DELETE FROM login_security_locks WHERE identifier = ?", (user_dict["email"],))

                    # 2. Anonymize user record while keeping user row so orders retain valid user_id
                    anon_email = f"deleted_{user_id}_{int(now_ts.timestamp())}@anonymized.local"
                    anon_name = f"Deleted User #{user_id}"
                    admin_audit_note = (
                        f"[DELETED & ANONYMIZED] Safely removed by admin '{admin_email or 'admin'}' on {now_str}. "
                        f"Original Email: {user_dict['email']}. Original Name: {user_dict['name']}. "
                        f"{orders_count} legitimate subscription orders (${float(orders_total):.2f}) preserved for accounting integrity."
                    )

                    cursor.execute("""
                        UPDATE users SET
                            name = ?,
                            email = ?,
                            password_hash = 'DISABLED_ACCOUNT_LOGIN_REVOKED',
                            role = 'user',
                            status = 'Deleted',
                            subscription_status = 'cancelled',
                            plan = 'Free',
                            daily_limit = 0,
                            plan_expiry = 'Expired',
                            admin_notes = CASE
                                WHEN admin_notes IS NULL OR admin_notes = '' THEN ?
                                ELSE admin_notes || ' | ' || ?
                            END
                        WHERE id = ?
                    """, (anon_name, anon_email, admin_audit_note, admin_audit_note, user_id))

                    # 3. Update orders to record user deletion in notes while preserving financial data
                    cursor.execute("""
                        UPDATE subscription_orders SET
                            notes = CASE
                                WHEN notes IS NULL OR notes = '' THEN ?
                                ELSE notes || ' | ' || ?
                            END
                        WHERE user_id = ?
                    """, (
                        f"Customer #{user_id} deleted & anonymized on {now_str}",
                        f"Customer #{user_id} deleted & anonymized on {now_str}",
                        user_id
                    ))

                    # 4. Log security event in DB
                    try:
                        cursor.execute("""
                            INSERT INTO security_events_log (event_type, client_ip, identifier, details, timestamp)
                            VALUES (?, ?, ?, ?, ?)
                        """, (
                            "USER_DEACTIVATED_ANONYMIZED",
                            client_ip,
                            admin_email or "admin",
                            f"Admin {admin_email} safely deactivated & anonymized user #{user_id} ({user_dict['name']}, {user_dict['email']}). Preserved {orders_count} orders (${float(orders_total):.2f}).",
                            now_str
                        ))
                    except Exception:
                        pass

                    conn.commit()
                    return True, (
                        f"Customer '{user_dict['name']}' has been safely deactivated and personal details anonymized. "
                        f"{orders_count} financial order(s) totaling ${float(orders_total):.2f} were safely preserved for accounting compliance."
                    ), {
                        "action": "anonymized",
                        "user_id": user_id,
                        "orders_retained": orders_count,
                        "orders_total": float(orders_total)
                    }

                else:
                    # PERMANENT DELETION (0 financial orders)
                    cursor.execute("DELETE FROM user_favorites WHERE user_id = ?", (user_id,))
                    cursor.execute("DELETE FROM user_tool_usage WHERE user_id = ?", (user_id,))
                    cursor.execute("DELETE FROM login_security_locks WHERE identifier = ?", (user_dict["email"],))
                    cursor.execute("DELETE FROM users WHERE id = ?", (user_id,))

                    # Log security event in DB
                    try:
                        cursor.execute("""
                            INSERT INTO security_events_log (event_type, client_ip, identifier, details, timestamp)
                            VALUES (?, ?, ?, ?, ?)
                        """, (
                            "USER_PERMANENTLY_DELETED",
                            client_ip,
                            admin_email or "admin",
                            f"Admin {admin_email} permanently deleted customer #{user_id} ({user_dict['name']}, {user_dict['email']}) with 0 financial records.",
                            now_str
                        ))
                    except Exception:
                        pass

                    conn.commit()
                    return True, f"Customer '{user_dict['name']}' ({user_dict['email']}) has been permanently deleted.", {
                        "action": "deleted",
                        "user_id": user_id,
                        "orders_retained": 0,
                        "orders_total": 0.0
                    }

            except Exception as e:
                conn.rollback()
                return False, f"Database transaction failed: {str(e)}", {}

    def delete_user(self, user_id: int) -> bool:
        """Backwards compatible wrapper forwarding to safe_delete_or_deactivate_user."""
        success, _, _ = self.safe_delete_or_deactivate_user(user_id)
        return success

    def preview_test_cleanup(self) -> Dict[str, Any]:
        """
        Scans database for automated test accounts and test subscription orders.
        Strictly excludes legitimate users and administrator accounts.
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()

            # Find test users (excluding admin role and id 6)
            cursor.execute("""
                SELECT id, name, email, role, status, plan, created_at
                FROM users
                WHERE (
                    email LIKE '%test%'
                    OR name LIKE '%test%'
                    OR email LIKE 'zero_orders_%'
                    OR email LIKE 'guest_%@example.com'
                    OR email LIKE 'action_test%'
                )
                AND role != 'admin'
                AND id != 6
                ORDER BY id ASC
            """ )
            test_users = [dict(r) for r in cursor.fetchall()]

            # Find test orders (excluding orders made by admin id 6)
            cursor.execute("""
                SELECT id, order_code, user_name, user_email, plan, amount, currency, transaction_id, status, created_at
                FROM subscription_orders
                WHERE (
                    transaction_id LIKE '%TEST%'
                    OR transaction_id LIKE '%IDEMP%'
                    OR transaction_id LIKE '%LEGIT%'
                    OR transaction_id LIKE '%ACT-TEST%'
                    OR user_email LIKE '%test%'
                    OR user_email LIKE '%example.com%'
                    OR notes LIKE '%test%'
                )
                AND (user_id IS NULL OR user_id != 6)
                ORDER BY id ASC
            """ )
            test_orders = [dict(r) for r in cursor.fetchall()]
            total_amount = sum([float(o.get("amount") or 0.0) for o in test_orders])

            return {
                "success": True,
                "total_test_users": len(test_users),
                "total_test_orders": len(test_orders),
                "total_test_amount": round(total_amount, 2),
                "test_users": test_users,
                "test_orders": test_orders
            }

    def execute_test_cleanup(
        self,
        admin_user_id: int,
        admin_email: str,
        client_ip: str
    ) -> Tuple[bool, str, Dict[str, Any]]:
        """
        Safely purges confirmed automated test accounts and test subscription orders:
        1. Backs up database before any permanent cleanup via BackupService.
        2. Executes atomic transaction deleting test records.
        3. Protects all administrator accounts and real customer accounts.
        4. Logs audit trail.
        """
        # Step 1: Automatic SQLite Backup
        from backend.services.backup_service import BackupService
        backup_svc = BackupService()
        ok, msg, backup_path = backup_svc.create_backup()
        if not ok:
            return False, f"Automatic safety backup failed: {msg}. Aborting cleanup to protect database.", {}

        # Step 2: Fetch confirmed test records
        preview = self.preview_test_cleanup()
        test_users = preview.get("test_users", [])
        test_orders = preview.get("test_orders", [])

        user_ids = [u["id"] for u in test_users]
        order_ids = [o["id"] for o in test_orders]

        if not user_ids and not order_ids:
            return True, "No test accounts or test orders found to clean up.", {
                "backup_path": backup_path,
                "deleted_users_count": 0,
                "deleted_orders_count": 0
            }

        with self.get_connection() as conn:
            try:
                cursor = conn.cursor()
                now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

                # Delete test orders
                if order_ids:
                    placeholders = ",".join(["?"] * len(order_ids))
                    cursor.execute(f"DELETE FROM subscription_orders WHERE id IN ({placeholders})", order_ids)

                # Delete test user favorites & tool usage
                if user_ids:
                    u_placeholders = ",".join(["?"] * len(user_ids))
                    cursor.execute(f"DELETE FROM user_favorites WHERE user_id IN ({u_placeholders})", user_ids)
                    cursor.execute(f"DELETE FROM user_tool_usage WHERE user_id IN ({u_placeholders})", user_ids)
                    cursor.execute(
                        f"DELETE FROM users WHERE id IN ({u_placeholders}) AND role != 'admin' AND id != 6",
                        user_ids
                    )

                # Log audit event
                try:
                    cursor.execute("""
                        INSERT INTO security_events_log (event_type, client_ip, identifier, details, timestamp)
                        VALUES (?, ?, ?, ?, ?)
                    """, (
                        "AUTOMATED_TEST_CLEANUP",
                        client_ip,
                        admin_email,
                        f"Admin {admin_email} executed test data cleanup. Purged {len(user_ids)} test users and {len(order_ids)} test orders. Safety backup: {backup_path}",
                        now_str
                    ))
                except Exception:
                    pass

                conn.commit()
                return True, (
                    f"Successfully cleaned up {len(user_ids)} test user(s) and {len(order_ids)} test order(s). "
                    f"Safety database backup saved: {backup_path}"
                ), {
                    "backup_path": backup_path,
                    "deleted_users_count": len(user_ids),
                    "deleted_orders_count": len(order_ids)
                }

            except Exception as e:
                conn.rollback()
                return False, f"Test data cleanup transaction failed: {str(e)}", {}

    def reset_user_daily_quota(self, user_id: int) -> bool:
        today_str = datetime.date.today().isoformat()
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM user_tool_usage WHERE user_id = ? AND run_date = ?", (user_id, today_str))
            conn.commit()
            return True


    def record_user_tool_run(self, user_id: int, tool_id: str):
        today_str = datetime.date.today().isoformat()
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id, count FROM user_tool_usage WHERE user_id = ? AND tool_id = ? AND run_date = ?", (user_id, tool_id, today_str))
            row = cursor.fetchone()
            if row:
                cursor.execute("UPDATE user_tool_usage SET count = count + 1 WHERE id = ?", (row["id"],))
            else:
                cursor.execute("INSERT INTO user_tool_usage (user_id, tool_id, run_date, count) VALUES (?, ?, ?, 1)", (user_id, tool_id, today_str))
            conn.commit()

    def get_user_stats(self, user_id: int) -> Dict[str, Any]:
        today_str = datetime.date.today().isoformat()
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))
            user = cursor.fetchone()
            if not user:
                return {}

            u_dict = dict(user)

            # Today's runs
            cursor.execute("SELECT COALESCE(SUM(count), 0) FROM user_tool_usage WHERE user_id = ? AND run_date = ?", (user_id, today_str))
            today_usage = cursor.fetchone()[0] or 0

            # Total lifetime runs
            cursor.execute("SELECT COALESCE(SUM(count), 0) FROM user_tool_usage WHERE user_id = ?", (user_id,))
            total_runs = cursor.fetchone()[0] or 0

            # Favorites count
            cursor.execute("SELECT COUNT(*) FROM user_favorites WHERE user_id = ?", (user_id,))
            fav_count = cursor.fetchone()[0] or 0

            limit = u_dict.get("daily_limit") or (999999 if (u_dict.get("plan") or "").lower() == "pro" else 5)

            return {
                "user": u_dict,
                "today_usage": today_usage,
                "daily_limit": limit,
                "remaining_quota": max(0, limit - today_usage) if limit < 999999 else "Unlimited",
                "total_runs": total_runs,
                "favorite_count": fav_count,
                "plan": u_dict.get("plan", "Free"),
                "role": u_dict.get("role", "user")
            }

    def get_user_recent_runs(self, user_id: int, limit: int = 6) -> List[Dict[str, Any]]:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT u.tool_id, u.run_date, u.count, t.name, t.slug, t.category, t.icon, t.avg_speed_ms
                FROM user_tool_usage u
                LEFT JOIN tools t ON u.tool_id = t.id OR u.tool_id = t.slug
                WHERE u.user_id = ?
                ORDER BY u.id DESC LIMIT ?
            """, (user_id, limit))
            return [dict(r) for r in cursor.fetchall()]

    def get_user_favorites(self, user_id: int) -> List[Dict[str, Any]]:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT f.tool_id, t.name, t.slug, t.category, t.icon, t.description
                FROM user_favorites f
                LEFT JOIN tools t ON f.tool_id = t.id OR f.tool_id = t.slug
                WHERE f.user_id = ?
                ORDER BY f.id DESC
            """, (user_id,))
            return [dict(r) for r in cursor.fetchall()]

    def get_all_settings(self) -> Dict[str, Any]:
        """Fetch all key-value platform settings from SQLite."""
        try:
            with self.get_connection() as conn:
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS platform_settings (
                        key TEXT PRIMARY KEY,
                        value TEXT,
                        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    );
                """)
                cursor = conn.cursor()
                cursor.execute("SELECT key, value FROM platform_settings")
                return {row["key"]: row["value"] for row in cursor.fetchall()}
        except Exception:
            return {}

    def update_settings(self, settings_dict: Dict[str, Any]) -> bool:
        """Update or insert key-value platform settings in SQLite."""
        try:
            with self.get_connection() as conn:
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS platform_settings (
                        key TEXT PRIMARY KEY,
                        value TEXT,
                        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    );
                """)
                cursor = conn.cursor()
                for k, v in settings_dict.items():
                    cursor.execute("""
                        INSERT INTO platform_settings (key, value, updated_at)
                        VALUES (?, ?, CURRENT_TIMESTAMP)
                        ON CONFLICT(key) DO UPDATE SET value = excluded.value, updated_at = CURRENT_TIMESTAMP
                    """, (str(k), str(v)))
                conn.commit()
                return True
        except Exception:
            return False


    # --- TOOL-SPECIFIC SEO CONTENT ---

    def migrate_tool_seo_tables(self):
        """Ensure tool_seo_content table exists in SQLite database."""
        try:
            with self.get_connection() as conn:
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS tool_seo_content (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        tool_id TEXT UNIQUE NOT NULL,
                        article_heading TEXT,
                        article_intro TEXT,
                        article_body_html TEXT,
                        custom_how_to TEXT,
                        custom_faqs TEXT,
                        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        FOREIGN KEY(tool_id) REFERENCES tools(id) ON DELETE CASCADE
                    );
                """)
                conn.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_tool_seo_content_tool_id ON tool_seo_content(tool_id);")
                conn.commit()
        except Exception:
            pass

    def get_tool_seo_content(self, identifier: str) -> Optional[Dict[str, Any]]:
        """Retrieve tool-specific SEO article content for a tool by id or slug."""
        if not identifier:
            return None
        tool = self.get_tool_by_id_or_slug(identifier)
        if not tool:
            return None
        real_id = tool["id"]

        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT * FROM tool_seo_content WHERE tool_id = ?", (real_id,))
                row = cursor.fetchone()
                if not row:
                    return None
                data = dict(row)
                if data.get("custom_faqs"):
                    try:
                        import json
                        data["faqs_list"] = json.loads(data["custom_faqs"])
                    except Exception:
                        data["faqs_list"] = []
                else:
                    data["faqs_list"] = []

                if data.get("custom_how_to"):
                    try:
                        import json
                        data["how_to_list"] = json.loads(data["custom_how_to"])
                    except Exception:
                        data["how_to_list"] = []
                else:
                    data["how_to_list"] = []
                return data
        except Exception:
            return None

    def save_tool_seo_content(self, identifier: str, data: Dict[str, Any]) -> bool:
        """Upsert tool-specific SEO article content for a tool."""
        if not identifier:
            return False
        tool = self.get_tool_by_id_or_slug(identifier)
        if not tool:
            return False
        real_id = tool["id"]

        heading = (data.get("article_heading") or "").strip()
        intro = (data.get("article_intro") or "").strip()
        body_html = (data.get("article_body_html") or "").strip()
        how_to = data.get("custom_how_to") or ""
        if isinstance(how_to, (list, dict)):
            import json
            how_to = json.dumps(how_to)
        elif isinstance(how_to, str):
            how_to = how_to.strip()

        faqs = data.get("custom_faqs") or ""
        if isinstance(faqs, (list, dict)):
            import json
            faqs = json.dumps(faqs)
        elif isinstance(faqs, str):
            faqs = faqs.strip()

        try:
            with self.get_connection() as conn:
                conn.execute("""
                    INSERT INTO tool_seo_content (
                        tool_id, article_heading, article_intro, article_body_html,
                        custom_how_to, custom_faqs, updated_at
                    ) VALUES (?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
                    ON CONFLICT(tool_id) DO UPDATE SET
                        article_heading = excluded.article_heading,
                        article_intro = excluded.article_intro,
                        article_body_html = excluded.article_body_html,
                        custom_how_to = excluded.custom_how_to,
                        custom_faqs = excluded.custom_faqs,
                        updated_at = CURRENT_TIMESTAMP;
                """, (real_id, heading, intro, body_html, how_to, faqs))
                conn.commit()
                return True
        except Exception:
            return False

    def delete_tool_seo_content(self, identifier: str) -> bool:
        """Clear/remove custom SEO article content for a tool, restoring default fallback."""
        if not identifier:
            return False
        tool = self.get_tool_by_id_or_slug(identifier)
        if not tool:
            return False
        real_id = tool["id"]

        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("DELETE FROM tool_seo_content WHERE tool_id = ?", (real_id,))
                conn.commit()
                return True
        except Exception:
            return False


    # =========================================================================
    # SUBSCRIPTION PLANS (from platform_settings JSON) & ORDERS TABLE
    # =========================================================================

    def migrate_subscription_tables(self):
        """Create subscription_orders table if it does not already exist."""
        try:
            with self.get_connection() as conn:
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS subscription_orders (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        order_code TEXT UNIQUE NOT NULL,
                        user_id INTEGER,
                        user_name TEXT NOT NULL DEFAULT '',
                        user_email TEXT NOT NULL DEFAULT '',
                        plan TEXT NOT NULL,
                        billing_cycle TEXT NOT NULL DEFAULT 'monthly',
                        amount REAL NOT NULL DEFAULT 0.0,
                        currency TEXT NOT NULL DEFAULT 'usd',
                        payment_method TEXT DEFAULT 'Manual Bank Transfer',
                        payment_type TEXT DEFAULT 'manual',
                        transaction_id TEXT DEFAULT '',
                        receipt_proof TEXT DEFAULT '',
                        notes TEXT DEFAULT '',
                        provider TEXT DEFAULT '',
                        provider_session_id TEXT DEFAULT '',
                        provider_event_id TEXT DEFAULT '',
                        status TEXT NOT NULL DEFAULT 'Pending',
                        rejection_reason TEXT DEFAULT '',
                        approved_by INTEGER,
                        approved_at TIMESTAMP,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                """)
                conn.execute("CREATE INDEX IF NOT EXISTS idx_sub_orders_user ON subscription_orders(user_id)")
                conn.execute("CREATE INDEX IF NOT EXISTS idx_sub_orders_status ON subscription_orders(status)")
                conn.execute("CREATE INDEX IF NOT EXISTS idx_sub_orders_created ON subscription_orders(created_at)")
                conn.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_sub_orders_order_code ON subscription_orders(order_code)")
                conn.commit()
        except Exception as e:
            print(f"Notice: subscription_orders migration error: {e}")

    def get_all_plans(self, only_active: bool = False) -> List[Dict[str, Any]]:
        """Load subscription plans stored as JSON in platform_settings."""
        import json as _json
        plans = None
        try:
            settings = self.get_all_settings()
            raw = settings.get("subscription_plans", "")
            if raw:
                plans = _json.loads(raw)
        except Exception:
            plans = None

        if not plans:
            # Standard factory defaults
            plans = [
                {"id": "free",  "name": "Free Starter",   "badge": "COMMUNITY", "price_monthly": 0,  "price_yearly": 0,   "daily_limit": 10,   "credits": 100,   "batch_limit": 1,  "max_file_size_mb": 5,   "api_access": 0, "priority_support": 0, "is_active": 1, "features": "10 runs/day\nBasic tool conversions\nCommunity Support"},
                {"id": "plus",  "name": "Plus Creator",   "badge": "MOST POPULAR", "price_monthly": 12, "price_yearly": 99,  "daily_limit": 150,  "credits": 1500,  "batch_limit": 15, "max_file_size_mb": 60,  "api_access": 1, "priority_support": 1, "is_active": 1, "features": "150 runs/day\nBatch Processing\nPriority Support"},
                {"id": "pro",   "name": "Pro Enterprise", "badge": "DEVELOPER", "price_monthly": 19, "price_yearly": 169, "daily_limit": 1000, "credits": 10000, "batch_limit": 50, "max_file_size_mb": 200, "api_access": 1, "priority_support": 1, "is_active": 1, "features": "Unlimited runs\nFull REST API & CLI keys\nPriority background workers\n24/7 Dedicated Support"},
            ]

        for p in plans:
            p["price_monthly"] = float(p.get("price_monthly", 0))
            p["price_yearly"] = float(p.get("price_yearly", 0))
            m = p["price_monthly"]
            y = p["price_yearly"]
            if m > 0 and y > 0 and (12 * m) > y:
                p["savings_pct"] = int(round(((12 * m - y) / (12 * m)) * 100))
            else:
                p["savings_pct"] = 0
            feat = p.get("features", "")
            if isinstance(feat, str):
                p["features_list"] = [line.strip() for line in feat.split("\n") if line.strip()]
            elif isinstance(feat, list):
                p["features_list"] = feat

        if only_active:
            plans = [p for p in plans if p.get("is_active", 1)]

        return plans

    def get_plan_by_id(self, plan_id: str) -> Optional[Dict[str, Any]]:
        """Return a single plan dict by its ID (e.g. 'plus', 'pro') or Name."""
        if not plan_id:
            return None
        target = plan_id.strip().lower()
        plans = self.get_all_plans()
        # 1. Exact ID match
        for p in plans:
            if (p.get("id") or "").lower() == target:
                return p
        # 2. Exact Name match
        for p in plans:
            if (p.get("name") or "").lower() == target:
                return p
        # 3. Normalized / prefix match
        for p in plans:
            pid = (p.get("id") or "").lower()
            pname = (p.get("name") or "").lower()
            if target == pid or target in pid or pid in target or target in pname:
                return p
        return None

    def create_subscription_order(
        self,
        user_id: Optional[int],
        user_name: str,
        user_email: str,
        plan: str,
        billing_cycle: str,
        amount: float,
        payment_method: str = "Manual Bank Transfer",
        transaction_id: str = "",
        receipt_proof: str = "",
        notes: str = "",
        payment_type: str = "manual",
        provider: str = "",
        provider_session_id: str = "",
        status: str = "Pending",
        order_code: str = ""
    ) -> Dict[str, Any]:
        """Create a new subscription order record and return it."""
        import uuid, datetime as _dt
        self.migrate_subscription_tables()
        if not order_code:
            now_str = _dt.datetime.now().strftime("%Y%m")
            order_code = f"ORD-{now_str}-{uuid.uuid4().hex[:6].upper()}"
        with self.get_connection() as conn:
            cursor = conn.cursor()

            # 1. Idempotency Check: Existing Transaction ID
            if transaction_id and str(transaction_id).strip():
                clean_tx = str(transaction_id).strip()
                cursor.execute("""
                    SELECT * FROM subscription_orders 
                    WHERE LOWER(transaction_id) = LOWER(?) 
                    ORDER BY id ASC LIMIT 1
                """, (clean_tx,))
                existing_tx = cursor.fetchone()
                if existing_tx:
                    return dict(existing_tx)

            # 2. Idempotency Check: Existing Provider Session ID
            if provider_session_id and str(provider_session_id).strip():
                clean_sess = str(provider_session_id).strip()
                cursor.execute("""
                    SELECT * FROM subscription_orders 
                    WHERE provider_session_id = ? 
                    ORDER BY id ASC LIMIT 1
                """, (clean_sess,))
                existing_sess = cursor.fetchone()
                if existing_sess:
                    return dict(existing_sess)

            # 3. Short-window double-submit protection (within 5 seconds for same user_email, plan, amount)
            if user_email and str(user_email).strip():
                cursor.execute("""
                    SELECT * FROM subscription_orders
                    WHERE LOWER(user_email) = LOWER(?)
                      AND plan = ?
                      AND amount = ?
                      AND status = 'Pending'
                      AND created_at >= datetime('now', '-5 seconds')
                    ORDER BY id DESC LIMIT 1
                """, (user_email.strip().lower(), plan, amount))
                recent = cursor.fetchone()
                if recent:
                    return dict(recent)

            cursor.execute("""
                INSERT INTO subscription_orders
                    (order_code, user_id, user_name, user_email, plan, billing_cycle, amount,
                     payment_method, transaction_id, receipt_proof, notes, payment_type,
                     provider, provider_session_id, status)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                order_code, user_id, user_name, user_email, plan, billing_cycle, amount,
                payment_method, transaction_id, receipt_proof, notes, payment_type,
                provider, provider_session_id, status
            ))
            conn.commit()
            order_id = cursor.lastrowid
            cursor.execute("SELECT * FROM subscription_orders WHERE id = ?", (order_id,))
            row = cursor.fetchone()
            return dict(row) if row else {"id": order_id, "order_code": order_code}

    def get_subscription_orders(
        self,
        status_filter: str = "all",
        search: str = "",
        limit: int = 200
    ) -> List[Dict[str, Any]]:
        """Fetch subscription orders enriched with current user plan."""
        self.migrate_subscription_tables()
        with self.get_connection() as conn:
            cursor = conn.cursor()
            query = """
                SELECT so.*,
                       COALESCE(u.plan, 'Free') as current_user_plan,
                       u.role as user_role
                FROM subscription_orders so
                LEFT JOIN users u ON so.user_id = u.id
                WHERE 1=1
            """
            params: List[Any] = []
            if status_filter and status_filter.lower() != "all":
                query += " AND LOWER(so.status) = ?"
                params.append(status_filter.lower())
            if search:
                query += " AND (LOWER(so.order_code) LIKE ? OR LOWER(so.user_name) LIKE ? OR LOWER(so.user_email) LIKE ? OR LOWER(so.transaction_id) LIKE ?)"
                s = f"%{search.lower()}%"
                params.extend([s, s, s, s])
            query += " ORDER BY so.id DESC LIMIT ?"
            params.append(limit)
            cursor.execute(query, params)
            return [dict(r) for r in cursor.fetchall()]

    def get_subscription_order_by_id(self, order_id: int) -> Optional[Dict[str, Any]]:
        self.migrate_subscription_tables()
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM subscription_orders WHERE id = ?", (order_id,))
            ord_row = cursor.fetchone()
            if not ord_row:
                return None
            order = dict(ord_row)

            # Match registered customer profile
            user_data = None
            ord_email = (order.get("user_email") or "").strip()
            ord_uid = order.get("user_id")

            # 1. Match by email first
            if ord_email:
                cursor.execute("""
                    SELECT id, name, email, role, plan, daily_limit, status, subscription_status, plan_expiry
                    FROM users WHERE LOWER(email) = LOWER(?)
                """, (ord_email,))
                u_row = cursor.fetchone()
                if u_row:
                    user_data = dict(u_row)

            # 2. If not found by email, check user_id (avoid admin overwrite if email differs)
            if not user_data and ord_uid:
                cursor.execute("""
                    SELECT id, name, email, role, plan, daily_limit, status, subscription_status, plan_expiry
                    FROM users WHERE id = ?
                """, (ord_uid,))
                u_row = cursor.fetchone()
                if u_row:
                    cand = dict(u_row)
                    if (cand.get("role") or "").lower() != "admin" or (cand.get("email", "").lower() == ord_email.lower()):
                        user_data = cand

            if user_data:
                order["current_user_plan"] = user_data.get("plan") or "Free Starter"
                order["user_role"] = user_data.get("role") or "user"
                order["account_email"] = user_data.get("email") or ord_email
                order["user_registered"] = True
                order["user_id"] = user_data.get("id")
            else:
                order["current_user_plan"] = order.get("plan") or "Free Starter"
                order["user_role"] = "guest"
                order["account_email"] = ord_email or "Unregistered"
                order["user_registered"] = False

            return order

    def get_subscription_order_by_session_id(self, session_id: str) -> Optional[Dict[str, Any]]:
        self.migrate_subscription_tables()
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM subscription_orders WHERE provider_session_id = ?", (session_id,))
            row = cursor.fetchone()
            return dict(row) if row else None

    def get_subscription_order_by_event_id(self, event_id: str) -> Optional[Dict[str, Any]]:
        self.migrate_subscription_tables()
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM subscription_orders WHERE provider_event_id = ?", (event_id,))
            row = cursor.fetchone()
            return dict(row) if row else None

    def get_subscription_metrics(self) -> Dict[str, Any]:
        """Return aggregate metrics for the admin subscription dashboard."""
        self.migrate_subscription_tables()
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT status, COUNT(*) as cnt, COALESCE(SUM(amount),0) as rev FROM subscription_orders GROUP BY status")
            rows = cursor.fetchall()
        counts = {}
        revenue_by_status = {}
        for r in rows:
            s = (r["status"] or "Pending").lower()
            counts[s] = r["cnt"]
            revenue_by_status[s] = float(r["rev"] or 0)
        total = sum(counts.values())
        # Map status names used in the admin UI
        pending  = counts.get("pending", 0)
        approved = counts.get("approved", 0) + counts.get("paid", 0) + counts.get("active", 0)
        rejected = counts.get("rejected", 0) + counts.get("failed", 0)
        total_revenue = revenue_by_status.get("approved", 0) + revenue_by_status.get("paid", 0)
        return {
            "total": total,
            "pending": pending,
            "approved": approved,
            "rejected": rejected,
            "total_revenue": total_revenue,
        }

    def approve_subscription_order(
        self,
        order_id: int,
        approved_by: int
    ) -> Optional[Dict[str, Any]]:
        """Mark an order Approved and upgrade the user's plan."""
        import datetime as _dt
        self.migrate_subscription_tables()
        order = self.get_subscription_order_by_id(order_id)
        if not order:
            return None

        # Determine daily_limit from plan config
        plan_id = (order.get("plan") or "").lower()
        plan_obj = self.get_plan_by_id(plan_id)
        daily_limit = int(plan_obj.get("daily_limit", 100)) if plan_obj else 100

        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE subscription_orders
                SET status = 'Approved', approved_by = ?, approved_at = CURRENT_TIMESTAMP,
                    updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
            """, (approved_by, order_id))
            # Upgrade user plan in users table
            if order.get("user_id"):
                plan_name = plan_obj.get("name", order["plan"]) if plan_obj else order["plan"]
                cursor.execute(
                    "UPDATE users SET plan = ?, daily_limit = ?, subscription_status = 'active', plan_source = 'purchase' WHERE id = ?",
                    (plan_name, daily_limit, order["user_id"])
                )
            conn.commit()
        return self.get_subscription_order_by_id(order_id)

    def reject_subscription_order(
        self,
        order_id: int,
        rejected_by: int,
        reason: str = ""
    ) -> Optional[Dict[str, Any]]:
        """Mark an order Rejected without changing the user's plan."""
        self.migrate_subscription_tables()
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE subscription_orders
                SET status = 'Rejected', rejection_reason = ?,
                    approved_by = ?, updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
            """, (reason, rejected_by, order_id))
            conn.commit()
        return self.get_subscription_order_by_id(order_id)

    def mark_order_paid(
        self,
        order_id: int,
        provider_event_id: str = ""
    ) -> Optional[Dict[str, Any]]:
        """Mark a Stripe-verified order as Paid and upgrade user plan."""
        self.migrate_subscription_tables()
        order = self.get_subscription_order_by_id(order_id)
        if not order:
            return None
        plan_id = (order.get("plan") or "").lower()
        plan_obj = self.get_plan_by_id(plan_id)
        daily_limit = int(plan_obj.get("daily_limit", 100)) if plan_obj else 100
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE subscription_orders
                SET status = 'Paid', provider_event_id = ?, updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
            """, (provider_event_id, order_id))
            if order.get("user_id"):
                plan_name = plan_obj.get("name", order["plan"]) if plan_obj else order["plan"]
                cursor.execute(
                    "UPDATE users SET plan = ?, daily_limit = ?, subscription_status = 'active', plan_source = 'purchase' WHERE id = ?",
                    (plan_name, daily_limit, order["user_id"])
                )
            conn.commit()
        return self.get_subscription_order_by_id(order_id)

    def mark_order_failed(self, order_id: int, reason: str = "") -> None:
        self.migrate_subscription_tables()
        with self.get_connection() as conn:
            conn.execute(
                "UPDATE subscription_orders SET status='Failed', rejection_reason=?, updated_at=CURRENT_TIMESTAMP WHERE id=?",
                (reason, order_id)
            )
            conn.commit()

    def mark_order_refunded(self, order_id: int, reason: str = "") -> None:
        self.migrate_subscription_tables()
        with self.get_connection() as conn:
            conn.execute(
                "UPDATE subscription_orders SET status='Refunded', rejection_reason=?, updated_at=CURRENT_TIMESTAMP WHERE id=?",
                (reason, order_id)
            )
            conn.commit()

    def check_duplicate_transaction(self, transaction_id: str, exclude_order_id: int = 0) -> bool:
        """Return True if the same transaction_id already exists in another order."""
        if not transaction_id:
            return False
        self.migrate_subscription_tables()
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT id FROM subscription_orders WHERE transaction_id = ? AND id != ?",
                (transaction_id.strip(), exclude_order_id)
            )
            return cursor.fetchone() is not None


    def get_customer_360_details(
        self,
        user_id: Optional[int] = None,
        order_id: Optional[int] = None
    ) -> Optional[Dict[str, Any]]:
        """
        Fetch complete 360-degree customer information for admin inspection:
        - Customer profile (without sensitive password hashes)
        - Current subscription entitlements, limits, today's usage, and lifetime runs
        - Complete order history with duplicate-order analysis
        - Account activity and audit events from security_events_log
        """
        self.migrate_user_tables()
        self.migrate_subscription_tables()
        today_str = datetime.date.today().isoformat()

        with self.get_connection() as conn:
            cursor = conn.cursor()
            customer: Optional[Dict[str, Any]] = None
            customer_email = ""
            order_context = None

            # 1. If order_id provided, inspect order context first
            if order_id:
                cursor.execute("SELECT * FROM subscription_orders WHERE id = ?", (order_id,))
                ord_row = cursor.fetchone()
                if ord_row:
                    order_context = dict(ord_row)
                    ord_email = (order_context.get("user_email") or "").strip()
                    ord_uid = order_context.get("user_id")

                    # Match by email first
                    if ord_email:
                        cursor.execute("""
                            SELECT id, name, email, role, avatar_url, created_at, last_login,
                                   plan, daily_limit, status, subscription_status, plan_expiry,
                                   plan_source, admin_notes
                            FROM users
                            WHERE LOWER(email) = LOWER(?)
                        """, (ord_email,))
                        u_row = cursor.fetchone()
                        if u_row:
                            customer = dict(u_row)
                            customer_email = customer.get("email") or ord_email

                    # If not matched by email, match by user_id if valid non-admin or email matches
                    if not customer and ord_uid:
                        cursor.execute("""
                            SELECT id, name, email, role, avatar_url, created_at, last_login,
                                   plan, daily_limit, status, subscription_status, plan_expiry,
                                   plan_source, admin_notes
                            FROM users
                            WHERE id = ?
                        """, (ord_uid,))
                        u_row = cursor.fetchone()
                        if u_row:
                            cand = dict(u_row)
                            if (cand.get("role") or "").lower() != "admin" or (cand.get("email", "").lower() == ord_email.lower()):
                                customer = cand
                                customer_email = customer.get("email") or ""

                    # If still not found, construct synthetic customer profile
                    if not customer:
                        customer = {
                            "id": None,
                            "name": order_context.get("user_name") or "Guest Customer",
                            "email": ord_email or "No email provided",
                            "role": "guest",
                            "avatar_url": None,
                            "created_at": str(order_context.get("created_at") or "")[:10],
                            "last_login": None,
                            "plan": order_context.get("plan") or "Free Starter",
                            "daily_limit": 5,
                            "status": "Guest / Unregistered",
                            "subscription_status": str(order_context.get("status") or "Pending").lower(),
                            "plan_expiry": None,
                            "plan_source": "checkout_guest",
                            "admin_notes": "Order placed as guest / unlinked customer."
                        }
                        customer_email = ord_email

            # 2. Resolve via user_id if direct user query or order lacked customer
            if not customer and user_id:
                cursor.execute("""
                    SELECT id, name, email, role, avatar_url, created_at, last_login,
                           plan, daily_limit, status, subscription_status, plan_expiry,
                           plan_source, admin_notes
                    FROM users
                    WHERE id = ?
                """, (user_id,))
                u_row = cursor.fetchone()
                if u_row:
                    customer = dict(u_row)
                    customer_email = customer.get("email") or ""

            if not customer:
                return None

            # 3. Retrieve Complete Order History
            resolved_uid = customer.get("id")
            if resolved_uid and customer_email:
                cursor.execute("""
                    SELECT * FROM subscription_orders
                    WHERE user_id = ? OR (LOWER(user_email) = LOWER(?))
                    ORDER BY id DESC
                """, (resolved_uid, customer_email))
            elif resolved_uid:
                cursor.execute("""
                    SELECT * FROM subscription_orders
                    WHERE user_id = ?
                    ORDER BY id DESC
                """, (resolved_uid,))
            elif customer_email:
                cursor.execute("""
                    SELECT * FROM subscription_orders
                    WHERE LOWER(user_email) = LOWER(?)
                    ORDER BY id DESC
                """, (customer_email,))
            else:
                cursor.execute("SELECT * FROM subscription_orders WHERE 1=0")

            order_rows = cursor.fetchall()
            orders_list = [dict(r) for r in order_rows]

            # 4. Duplicate Order Analysis & Flagging
            tx_counts = {}
            for o in orders_list:
                tx = (o.get("transaction_id") or "").strip()
                if tx:
                    tx_counts[tx] = tx_counts.get(tx, 0) + 1

            duplicate_flags = []
            for o in orders_list:
                tx = (o.get("transaction_id") or "").strip()
                is_dupe = False
                reasons = []
                if tx and tx_counts.get(tx, 0) > 1:
                    is_dupe = True
                    reasons.append(f"Shares identical Transaction ID ({tx}) with {tx_counts[tx] - 1} other order(s)")
                
                o["is_suspected_duplicate"] = is_dupe
                o["duplicate_reasons"] = reasons
                if is_dupe and tx not in [d["tx"] for d in duplicate_flags]:
                    duplicate_flags.append({
                        "tx": tx,
                        "count": tx_counts[tx],
                        "reason": f"Transaction ID '{tx}' appears {tx_counts[tx]} times."
                    })

            # 5. Fetch Daily Usage & Lifetime Runs
            today_usage = 0
            total_runs = 0
            if resolved_uid:
                try:
                    cursor.execute("""
                        SELECT COALESCE(SUM(count), 0) FROM user_tool_usage 
                        WHERE user_id = ? AND run_date = ?
                    """, (resolved_uid, today_str))
                    r_today = cursor.fetchone()
                    today_usage = r_today[0] if r_today else 0

                    cursor.execute("""
                        SELECT COALESCE(SUM(count), 0) FROM user_tool_usage 
                        WHERE user_id = ?
                    """, (resolved_uid,))
                    r_total = cursor.fetchone()
                    total_runs = r_total[0] if r_total else 0
                except Exception as ex:
                    logger.error(f"Error fetching usage for customer {resolved_uid}: {ex}")
                    today_usage = 0
                    total_runs = 0

            customer["today_usage"] = today_usage
            customer["total_runs"] = total_runs

            # 6. Fetch Activity & Audit Logs
            activity_logs = []
            if customer_email:
                try:
                    cursor.execute("""
                        SELECT id, event_type, client_ip, details, timestamp
                        FROM security_events_log
                        WHERE LOWER(identifier) = LOWER(?)
                        ORDER BY id DESC LIMIT 15
                    """, (customer_email,))
                    activity_logs = [dict(r) for r in cursor.fetchall()]
                except Exception:
                    activity_logs = []

            return {
                "success": True,
                "customer": customer,
                "subscription": {
                    "current_plan": customer.get("plan") or "Free Starter",
                    "status": customer.get("subscription_status") or "active",
                    "expiry": customer.get("plan_expiry") or "Lifetime / No Expiration",
                    "source": customer.get("plan_source") or "default",
                    "daily_limit": customer.get("daily_limit") or 10,
                    "today_usage": today_usage,
                    "total_runs": total_runs
                },
                "orders": orders_list,
                "total_orders": len(orders_list),
                "duplicates_detected": len(duplicate_flags) > 0,
                "duplicate_flags": duplicate_flags,
                "activity_logs": activity_logs
            }



    # --- CONTACT MESSAGES & SUPPORT INBOX ---

    def migrate_contact_messages_table(self):
        """Ensure contact_messages table and indexes exist in SQLite."""
        try:
            with self.get_connection() as conn:
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS contact_messages (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        message_ref TEXT UNIQUE NOT NULL,
                        name TEXT NOT NULL,
                        email TEXT NOT NULL,
                        topic TEXT NOT NULL,
                        message TEXT NOT NULL,
                        status TEXT DEFAULT 'New',
                        admin_notes TEXT DEFAULT '',
                        reply_content TEXT DEFAULT '',
                        replied_at TIMESTAMP,
                        ip_address TEXT DEFAULT '',
                        user_agent TEXT DEFAULT '',
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    );
                """)
                conn.execute("CREATE INDEX IF NOT EXISTS idx_contact_messages_status ON contact_messages(status);")
                conn.execute("CREATE INDEX IF NOT EXISTS idx_contact_messages_created ON contact_messages(created_at DESC);")
                conn.execute("CREATE INDEX IF NOT EXISTS idx_contact_messages_ref ON contact_messages(message_ref);")
                conn.commit()
        except Exception as e:
            print(f"[DatabaseService] Warning: Failed to migrate contact_messages table: {e}")

    def create_contact_message(self, name: str, email: str, topic: str, message: str, ip_address: str = "", user_agent: str = "") -> Dict[str, Any]:
        """Save a validated customer message to database with a unique reference ID."""
        import secrets
        import datetime
        self.migrate_contact_messages_table()

        now = datetime.datetime.now()
        date_str = now.strftime("%Y%m%d")
        rand_hex = secrets.token_hex(2).upper()
        message_ref = f"MSG-{date_str}-{rand_hex}"

        name = (name or "").strip()
        email = (email or "").strip().lower()
        topic = (topic or "").strip()
        message = (message or "").strip()

        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO contact_messages (
                    message_ref, name, email, topic, message, status,
                    admin_notes, reply_content, ip_address, user_agent,
                    created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, 'New', '', '', ?, ?, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)
            """, (message_ref, name, email, topic, message, ip_address, user_agent))
            msg_id = cursor.lastrowid
            conn.commit()

            cursor.execute("SELECT * FROM contact_messages WHERE id = ?", (msg_id,))
            row = cursor.fetchone()
            return dict(row) if row else {
                "id": msg_id,
                "message_ref": message_ref,
                "name": name,
                "email": email,
                "topic": topic,
                "message": message,
                "status": "New",
                "created_at": str(now)
            }

    def get_contact_messages(self, status: Optional[str] = None, topic: Optional[str] = None, search: Optional[str] = None, page: int = 1, limit: int = 50) -> Tuple[List[Dict[str, Any]], int]:
        """Fetch filtered and paginated contact messages."""
        self.migrate_contact_messages_table()
        page = max(1, int(page))
        limit = max(1, min(100, int(limit)))
        offset = (page - 1) * limit

        query = "SELECT * FROM contact_messages WHERE 1=1"
        count_query = "SELECT COUNT(*) FROM contact_messages WHERE 1=1"
        params = []

        if status and status.lower() != "all":
            query += " AND LOWER(status) = LOWER(?)"
            count_query += " AND LOWER(status) = LOWER(?)"
            params.append(status.strip())

        if topic and topic.lower() != "all":
            query += " AND LOWER(topic) = LOWER(?)"
            count_query += " AND LOWER(topic) = LOWER(?)"
            params.append(topic.strip())

        if search and search.strip():
            term = f"%{search.strip().lower()}%"
            query += " AND (LOWER(name) LIKE ? OR LOWER(email) LIKE ? OR LOWER(topic) LIKE ? OR LOWER(message) LIKE ? OR LOWER(message_ref) LIKE ?)"
            count_query += " AND (LOWER(name) LIKE ? OR LOWER(email) LIKE ? OR LOWER(topic) LIKE ? OR LOWER(message) LIKE ? OR LOWER(message_ref) LIKE ?)"
            params.extend([term, term, term, term, term])

        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(count_query, params)
            total = cursor.fetchone()[0]

            query += " ORDER BY id DESC LIMIT ? OFFSET ?"
            cursor.execute(query, params + [limit, offset])
            rows = [dict(r) for r in cursor.fetchall()]

            return rows, total

    def get_contact_message_by_id(self, message_id: int) -> Optional[Dict[str, Any]]:
        """Fetch a single contact message by its primary key ID."""
        self.migrate_contact_messages_table()
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM contact_messages WHERE id = ?", (message_id,))
            row = cursor.fetchone()
            return dict(row) if row else None

    def get_contact_message_by_ref(self, message_ref: str) -> Optional[Dict[str, Any]]:
        """Fetch a single contact message by its public reference code."""
        self.migrate_contact_messages_table()
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM contact_messages WHERE message_ref = ?", (message_ref.strip(),))
            row = cursor.fetchone()
            return dict(row) if row else None

    def update_contact_message_status(self, message_id: int, status: str, admin_notes: Optional[str] = None) -> bool:
        """Update the workflow status and optional internal notes for a message."""
        self.migrate_contact_messages_table()
        valid_statuses = {"New", "In Progress", "Replied", "Resolved"}
        status_clean = status.strip()
        for s in valid_statuses:
            if s.lower() == status_clean.lower():
                status_clean = s
                break

        with self.get_connection() as conn:
            cursor = conn.cursor()
            if admin_notes is not None:
                cursor.execute("""
                    UPDATE contact_messages
                    SET status = ?, admin_notes = ?, updated_at = CURRENT_TIMESTAMP
                    WHERE id = ?
                """, (status_clean, admin_notes, message_id))
            else:
                cursor.execute("""
                    UPDATE contact_messages
                    SET status = ?, updated_at = CURRENT_TIMESTAMP
                    WHERE id = ?
                """, (status_clean, message_id))
            conn.commit()
            return cursor.rowcount > 0

    def save_contact_message_reply(self, message_id: int, reply_content: str, update_status: bool = True) -> bool:
        """Record an outbound reply on the message and update status to Replied."""
        self.migrate_contact_messages_table()
        with self.get_connection() as conn:
            cursor = conn.cursor()
            if update_status:
                cursor.execute("""
                    UPDATE contact_messages
                    SET reply_content = ?, replied_at = CURRENT_TIMESTAMP, status = 'Replied', updated_at = CURRENT_TIMESTAMP
                    WHERE id = ?
                """, (reply_content.strip(), message_id))
            else:
                cursor.execute("""
                    UPDATE contact_messages
                    SET reply_content = ?, replied_at = CURRENT_TIMESTAMP, updated_at = CURRENT_TIMESTAMP
                    WHERE id = ?
                """, (reply_content.strip(), message_id))
            conn.commit()
            return cursor.rowcount > 0

    def delete_contact_message(self, message_id: int) -> bool:
        """Permanently delete a contact message by ID."""
        self.migrate_contact_messages_table()
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM contact_messages WHERE id = ?", (message_id,))
            conn.commit()
            return cursor.rowcount > 0

    def get_contact_messages_metrics(self) -> Dict[str, int]:
        """Return aggregate KPI counts across all support messages."""
        self.migrate_contact_messages_table()
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT
                        COUNT(*) as total,
                        SUM(CASE WHEN LOWER(status) = 'new' THEN 1 ELSE 0 END) as count_new,
                        SUM(CASE WHEN LOWER(status) = 'in progress' THEN 1 ELSE 0 END) as in_progress,
                        SUM(CASE WHEN LOWER(status) = 'replied' THEN 1 ELSE 0 END) as replied,
                        SUM(CASE WHEN LOWER(status) = 'resolved' THEN 1 ELSE 0 END) as resolved
                    FROM contact_messages
                """)
                row = cursor.fetchone()
                if row:
                    return {
                        "total": row[0] or 0,
                        "new": row[1] or 0,
                        "in_progress": row[2] or 0,
                        "replied": row[3] or 0,
                        "resolved": row[4] or 0,
                    }
        except Exception:
            pass
        return {"total": 0, "new": 0, "in_progress": 0, "replied": 0, "resolved": 0}


database_service = DatabaseService()
# Run initial migration
database_service.migrate_user_tables()
database_service.migrate_tool_seo_tables()
database_service.migrate_subscription_tables()
database_service.migrate_contact_messages_table()


