import unittest
from backend.app import create_app

class TestSitemapManager(unittest.TestCase):
    def setUp(self):
        self.app = create_app()
        self.client = self.app.test_client()

    def test_sitemap_manager_page(self):
        with self.client.session_transaction() as sess:
            sess["user_id"] = 1
            sess["user_name"] = "Admin"
            sess["user_role"] = "admin"
            sess["is_admin"] = True

        res = self.client.get("/admin/sitemap")
        self.assertEqual(res.status_code, 200)
        html = res.data.decode("utf-8")
        self.assertIn("Sitemap Manager", html)
        self.assertIn("Generation Architecture", html)
        self.assertIn("Indexing Philosophy", html)
        self.assertIn("Compile XML & Execute Matrix", html)

    def test_sitemap_compile_api(self):
        with self.client.session_transaction() as sess:
            sess["user_id"] = 1
            sess["user_name"] = "Admin"
            sess["user_role"] = "admin"
            sess["is_admin"] = True

        res = self.client.post("/admin/api/sitemap/compile", json={
            "include_tools": True,
            "auto_ping": True,
            "custom_nodes": "https://testdomain.com/sample-custom-route\nhttps://testdomain.com/another-route"
        })
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertTrue(data.get("success"))
        self.assertIn("metrics", data)
        self.assertTrue(data.get("auto_ping"))

if __name__ == "__main__":
    unittest.main()
