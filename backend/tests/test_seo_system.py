import sys
import unittest
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(BASE_DIR))

from backend.app import create_app
from backend.services import database_service, seo_service


class TestSeoSystem(unittest.TestCase):
    def setUp(self):
        self.app = create_app()
        self.client = self.app.test_client()

    def test_01_database_schema_seo_columns(self):
        with database_service.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("PRAGMA table_info(tools);")
            cols = {row["name"] for row in cursor.fetchall()}
            expected = ["seo_title", "meta_description", "meta_keywords", "canonical_url", "og_image", "robots_meta", "schema_type"]
            for col in expected:
                self.assertIn(col, cols, f"Column {col} must exist in tools table")

    def test_02_global_seo_service(self):
        settings = seo_service.get_global_seo_settings()
        self.assertIn("meta_title", settings)
        self.assertIn("meta_description", settings)
        self.assertIn("canonical_domain", settings)
        self.assertIn("robots_indexing", settings)

        # Test updating global SEO
        success = seo_service.update_global_seo_settings({
            "meta_title": "ToolVerse — Universal Developer & Media Utilities",
            "meta_description": "Top-tier private developer sandbox with 68+ online utilities.",
            "canonical_domain": "https://museaiseotools.com"
        })
        self.assertTrue(success)
        updated = seo_service.get_global_seo_settings()
        self.assertEqual(updated["meta_title"], "ToolVerse — Universal Developer & Media Utilities")

    def test_03_tool_seo_update_and_ai_generate(self):
        tools = database_service.get_all_tools()
        self.assertGreater(len(tools), 0, "There should be tools in database")
        target_tool = tools[0]
        tool_id = target_tool["id"]
        original_seo = {
            "seo_title": target_tool.get("seo_title", ""),
            "meta_description": target_tool.get("meta_description", ""),
            "meta_keywords": target_tool.get("meta_keywords", ""),
            "canonical_url": target_tool.get("canonical_url", ""),
            "robots_meta": target_tool.get("robots_meta", "index, follow"),
            "schema_type": target_tool.get("schema_type", "WebApplication")
        }

        try:
            # Test AI generation
            ai_meta = seo_service.generate_ai_tool_seo(target_tool)
            self.assertTrue(ai_meta["seo_title"].endswith("ToolVerse"))
            self.assertIn(target_tool["name"].lower(), ai_meta["meta_keywords"].lower())

            # Test DB update
            test_payload = {
                "seo_title": f"Best Online {target_tool['name']} - Fast & Free | ToolVerse",
                "meta_description": f"Use the high-speed online {target_tool['name']} for instant browser processing.",
                "meta_keywords": f"{target_tool['name']}, free utility, toolverse",
                "canonical_url": f"/tool/{target_tool['slug']}",
                "robots_meta": "index, follow",
                "schema_type": "SoftwareApplication"
            }
            success = database_service.update_tool_seo(tool_id, test_payload)
            self.assertTrue(success)

            # Verify persistence
            fetched = database_service.get_tool_by_id_or_slug(tool_id)
            self.assertEqual(fetched["seo_title"], test_payload["seo_title"])
            self.assertEqual(fetched["meta_description"], test_payload["meta_description"])
            self.assertEqual(fetched["schema_type"], "SoftwareApplication")
        finally:
            database_service.update_tool_seo(tool_id, original_seo)

    def test_04_admin_seo_route_access(self):
        with self.client.session_transaction() as sess:
            sess["user_id"] = 1
            sess["user_name"] = "Alex Dev"
            sess["user_role"] = "admin"

        resp = self.client.get("/admin/seo")
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b"SEO Studio", resp.data)
        self.assertIn(b"Global Website SEO", resp.data)
        self.assertIn(b"Per-Tool SEO Directory", resp.data)

    def test_05_api_endpoints(self):
        with self.client.session_transaction() as sess:
            sess["user_id"] = 1
            sess["user_role"] = "admin"

        # Global SEO API
        resp = self.client.post("/api/seo/global", json={
            "meta_title": "ToolVerse — Ultra High Speed Online Tools",
            "robots_indexing": "index, follow"
        })
        self.assertEqual(resp.status_code, 200)
        self.assertTrue(resp.get_json()["success"])

        # Tool SEO API
        tools = database_service.get_all_tools()
        t = tools[0]
        t_id = t["id"]
        original_seo = {
            "seo_title": t.get("seo_title", ""),
            "meta_description": t.get("meta_description", ""),
            "meta_keywords": t.get("meta_keywords", ""),
            "canonical_url": t.get("canonical_url", ""),
            "robots_meta": t.get("robots_meta", "index, follow"),
            "schema_type": t.get("schema_type", "WebApplication")
        }

        try:
            resp_tool = self.client.post(f"/api/seo/tools/{t_id}", json={
                "seo_title": "Temporary Test Title",
                "meta_description": "Temporary Test Description"
            })
            self.assertEqual(resp_tool.status_code, 200)
            self.assertTrue(resp_tool.get_json()["success"])

            # AI Generate API
            resp_ai = self.client.post(f"/api/seo/tools/{t_id}/ai-generate")
            self.assertEqual(resp_ai.status_code, 200)
            self.assertIn("seo_title", resp_ai.get_json()["data"])
        finally:
            # Restore genuine production SEO data
            database_service.update_tool_seo(t_id, original_seo)

    def test_06_public_tool_page_seo_injection(self):
        tools = database_service.get_all_tools(only_active=True)
        if not tools:
            return
        t = tools[0]
        resp = self.client.get(f"/tool/{t['slug']}")
        self.assertEqual(resp.status_code, 200)
        # Check that title, meta description, and schema ld+json are rendered
        html = resp.data.decode("utf-8")
        self.assertIn("<title>", html)
        self.assertIn('meta name="description"', html)
        self.assertIn('application/ld+json', html)

    def test_07_robots_txt_endpoint(self):
        resp = self.client.get("/robots.txt")
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b"User-agent: *", resp.data)
        self.assertIn(b"Sitemap:", resp.data)


if __name__ == "__main__":
    unittest.main()
