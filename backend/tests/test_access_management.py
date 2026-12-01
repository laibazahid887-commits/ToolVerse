import unittest
import json
from backend.app import create_app
from backend.services.database_service import database_service

class TestAccessManagement(unittest.TestCase):
    def setUp(self):
        self.app = create_app()
        self.client = self.app.test_client()

    def test_access_management_page(self):
        with self.client.session_transaction() as sess:
            sess["user_id"] = 1
            sess["user_name"] = "Admin"
            sess["user_role"] = "admin"
            sess["is_admin"] = True

        res = self.client.get("/admin/team")
        self.assertEqual(res.status_code, 200)
        html = res.data.decode("utf-8")
        self.assertIn("Access Management", html)
        self.assertIn("Role Permissions & Section Visibility", html)
        self.assertIn("Send Invite", html)

    def test_role_permissions_api(self):
        with self.client.session_transaction() as sess:
            sess["user_id"] = 1
            sess["user_name"] = "Admin"
            sess["user_role"] = "admin"
            sess["is_admin"] = True

        # Test Save
        save_res = self.client.post("/admin/api/roles/permissions/save", json={
            "role": "editor",
            "permissions": ["dashboard", "main_pages", "blog_posts"]
        })
        self.assertEqual(save_res.status_code, 200)
        data = save_res.get_json()
        self.assertTrue(data.get("success"))

        # Test Get
        get_res = self.client.get("/admin/api/roles/permissions")
        self.assertEqual(get_res.status_code, 200)
        perms = get_res.get_json().get("permissions", {})
        self.assertIn("editor", perms)
        self.assertEqual(perms["editor"], ["dashboard", "main_pages", "blog_posts"])

if __name__ == "__main__":
    unittest.main()
