from typing import List, Optional, Dict, Any
from backend.models.category import Category




class CategoriesService:
    def __init__(self, db_service=None):
        if db_service:
            self.db = db_service
        else:
            from backend.services.database_service import database_service
            self.db = database_service

    def get_all(self) -> List[Dict[str, Any]]:
        category_icons = {
            "Developer Utilities": "code",
            "Text & Writing Analysis": "edit_note",
            "Security & Sandbox": "lock",
            "SEO & Web Audits": "travel_explore",
            "Image & Media Tools": "image",
            "Math & Calculations": "calculate",
            "Network & DNS Tools": "hub",
            "Data & Conversions": "database"
        }
        
        category_descriptions = {
            "Developer Utilities": "Base64 encoder, JSON formatter, URL encoder, and UUID generators",
            "Text & Writing Analysis": "Word counters, text case converters, and statistics analyzers",
            "Security & Sandbox": "Cryptographic hashes, JWT inspector, and secure password tools",
            "SEO & Web Audits": "Meta tag analyzer and SEO web auditing tools",
            "Image & Media Tools": "Image optimization and media processing utilities",
            "Math & Calculations": "Calculators and numerical computing tools",
            "Network & DNS Tools": "Network inspection and header utilities",
            "Data & Conversions": "Data structure formatters and converters"
        }

        # 1. Get all categories saved in SQLite database
        db_categories = self.db.get_all_categories() if self.db else []
        tools = self.db.get_all_tools() if self.db else []

        # Count active tools per category
        tool_counts = {}
        for t in tools:
            c_name = t.get("category", "General")
            tool_counts[c_name] = tool_counts.get(c_name, 0) + 1

        result = []
        seen_names = set()

        for c in db_categories:
            name = c["name"]
            seen_names.add(name)
            cat_obj = Category(
                id=c["id"],
                name=name,
                slug=c.get("slug") or f"/categories/{name.lower().replace(' ', '-')}",
                icon=c.get("icon") or category_icons.get(name, "folder"),
                tool_count=tool_counts.get(name, 0),
                status=c.get("status", "Active"),
                show_in_nav=bool(c.get("show_in_nav", 1)),
                description=c.get("description") or category_descriptions.get(name, f"{name} tools and utilities")
            )
            result.append(cat_obj.to_dict())

        # 2. Also include any categories found from tools not yet in categories table
        for cat_name, count in tool_counts.items():
            if cat_name not in seen_names and cat_name != "General":
                slug = "/categories/" + cat_name.lower().replace(" & ", "-").replace(" ", "-")
                icon = category_icons.get(cat_name, "folder")
                desc = category_descriptions.get(cat_name, f"{cat_name} tools and utilities")
                
                # Auto-insert into DB so it has a real persistent ID
                if self.db:
                    new_cat = self.db.insert_category(cat_name, slug, icon, desc, "Active", True)
                    new_cat["tool_count"] = count
                    result.append(new_cat)
                seen_names.add(cat_name)

        return result

    def get_by_id(self, cat_id: int) -> Optional[Dict[str, Any]]:
        all_cats = self.get_all()
        for c in all_cats:
            if c["id"] == cat_id:
                return c
        return None

    def add_category(self, data: Dict[str, Any]) -> Dict[str, Any]:
        name = data.get("name", "").strip() or "New Category"
        slug = data.get("slug", "").strip()
        if not slug:
            slug = "/categories/" + name.lower().replace(" & ", "-").replace(" ", "-")
        icon = data.get("icon", "folder").strip() or "folder"
        description = data.get("description", "").strip()
        status = data.get("status", "Active")
        show_in_nav = bool(data.get("show_in_nav", True))

        if self.db:
            return self.db.insert_category(name, slug, icon, description, status, show_in_nav)
        
        return {
            "id": 1,
            "name": name,
            "slug": slug,
            "icon": icon,
            "description": description,
            "status": status,
            "show_in_nav": show_in_nav,
            "tool_count": 0
        }

    def update_category(self, cat_id: int, data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        if self.db:
            return self.db.update_category(cat_id, data)
        return None

    def delete_category(self, cat_id: int) -> bool:
        if self.db:
            return self.db.delete_category(cat_id)
        return False

    def toggle_visibility(self, cat_id: int, show: bool) -> Optional[Dict[str, Any]]:
        if self.db:
            return self.db.toggle_category_nav(cat_id, show)
        return None


categories_service = CategoriesService()
