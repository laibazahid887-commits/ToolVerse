import re
from typing import Optional, Dict, Any
from werkzeug.security import generate_password_hash, check_password_hash

from backend.services.database_service import database_service



class AuthService:
    def __init__(self):
        pass

    def validate_email(self, email: str) -> bool:
        if not email or not isinstance(email, str):
            return False
        pattern = r"^[\w\.-]+@[\w\.-]+\.\w+$"
        return bool(re.match(pattern, email.strip()))

    def get_user_by_email(self, email: str) -> Optional[Dict[str, Any]]:
        if not email:
            return None
        with database_service.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM users WHERE LOWER(email) = LOWER(?)", (email.strip(),))
            row = cursor.fetchone()
            return dict(row) if row else None

    def get_user_by_id(self, user_id: int) -> Optional[Dict[str, Any]]:
        if not user_id:
            return None
        with database_service.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id, name, email, role, plan, daily_limit, status, avatar_url, created_at, last_login FROM users WHERE id = ?", (user_id,))
            row = cursor.fetchone()
            return dict(row) if row else None

    def register_user(self, name: str, email: str, password: str, role: str = "user", plan: str = "Free", daily_limit: int = 5) -> Dict[str, Any]:
        name = (name or "").strip()
        email = (email or "").strip().lower()
        password = password or ""

        if not name or len(name) < 2:
            return {"success": False, "error": "Please provide a valid name (at least 2 characters)."}

        if not self.validate_email(email):
            return {"success": False, "error": "Please provide a valid email address."}

        if len(password) < 6:
            return {"success": False, "error": "Password must be at least 6 characters long."}

        existing = self.get_user_by_email(email)
        if existing:
            return {"success": False, "error": "An account with this email already exists."}

        password_hash = generate_password_hash(password)

        with database_service.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO users (name, email, password_hash, role, plan, daily_limit, status)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (name, email, password_hash, role, plan, daily_limit, "Active"))
            conn.commit()
            user_id = cursor.lastrowid

        user = self.get_user_by_id(user_id)
        return {"success": True, "user": user}

    def authenticate_user(self, email: str, password: str) -> Dict[str, Any]:
        email = (email or "").strip().lower()
        password = password or ""

        if not email or not password:
            return {"success": False, "error": "Email and password are required."}

        user = self.get_user_by_email(email)
        if not user:
            return {"success": False, "error": "Invalid email or password."}

        if not check_password_hash(user["password_hash"], password):
            return {"success": False, "error": "Invalid email or password."}

        if (user.get("status") or "Active").lower() == "suspended":
            return {"success": False, "error": "Your account has been suspended. Please contact support."}

        # Update last login timestamp
        with database_service.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("UPDATE users SET last_login = CURRENT_TIMESTAMP WHERE id = ?", (user["id"],))
            conn.commit()

        clean_user = {
            "id": user["id"],
            "name": user["name"],
            "email": user["email"],
            "role": user.get("role", "user"),
            "plan": user.get("plan", "Free"),
            "daily_limit": user.get("daily_limit", 5),
            "status": user.get("status", "Active"),
            "avatar_url": user.get("avatar_url", ""),
            "created_at": user.get("created_at")
        }
        return {"success": True, "user": clean_user}


auth_service = AuthService()

