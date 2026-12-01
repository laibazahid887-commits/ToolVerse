import sys
import unittest
from pathlib import Path

# Add project root to sys.path
root_dir = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(root_dir))

from backend.services.database_service import database_service
from run import app

class TestBundlePricing(unittest.TestCase):
    def setUp(self):
        self.app = app
        self.client = self.app.test_client()

    def test_database_bundles_crud(self):
        # 1. Check existing pre-seeded bundles
        bundles = database_service.get_all_bundles(only_active=False)
        self.assertGreaterEqual(len(bundles), 4, "Should have at least 4 pre-seeded bundles")

        # Verify first bundle has expected keys
        first = bundles[0]
        self.assertIn("name", first)
        self.assertIn("slug", first)
        self.assertIn("price_monthly", first)
        self.assertIn("price_yearly", first)
        self.assertIn("daily_run_limit", first)
        self.assertIn("tools_count", first)

        # 2. Create custom test bundle
        test_slug = "unit-test-bundle-abc"
        existing = database_service.get_bundle_by_id_or_slug(test_slug)
        if existing:
            database_service.delete_bundle(existing["id"])

        created = database_service.create_bundle(
            data={
                "name": "Unit Test Power Bundle",
                "slug": test_slug,
                "icon": "⚡",
                "badge_text": "50% OFF",
                "description": "A test bundle package created for automated unit testing.",
                "price_monthly": 12.50,
                "price_yearly": 95.00,
                "daily_run_limit": 200,
                "is_active": 1
            },
            tool_ids=["image-compressor", "qr-code-generator"]
        )
        self.assertIsNotNone(created)
        bundle_id = created["id"]

        # 3. Retrieve by ID and by Slug
        retrieved = database_service.get_bundle_by_id_or_slug(bundle_id)
        self.assertIsNotNone(retrieved)
        self.assertEqual(retrieved["slug"], test_slug)
        self.assertEqual(retrieved["price_monthly"], 12.50)
        self.assertEqual(retrieved["price_yearly"], 95.00)
        self.assertEqual(retrieved["daily_run_limit"], 200)
        self.assertGreaterEqual(retrieved["tools_count"], 1)

        # 4. Check tool relationship
        tool_bundles = database_service.get_bundles_for_tool("image-compressor")
        found = any(b["id"] == bundle_id for b in tool_bundles)
        self.assertTrue(found, "image-compressor should be in the tool's bundles list")

        # 5. Update bundle
        updated = database_service.update_bundle(
            bundle_id,
            data={
                "name": "Unit Test Power Bundle (Updated)",
                "price_monthly": 15.00,
                "price_yearly": 110.00,
                "daily_run_limit": 250
            },
            tool_ids=["image-compressor"]
        )
        self.assertEqual(updated["name"], "Unit Test Power Bundle (Updated)")
        self.assertEqual(updated["price_monthly"], 15.00)

        # 6. Toggle active
        toggled = database_service.toggle_bundle_active(bundle_id)
        self.assertEqual(toggled, 0)
        toggled_back = database_service.toggle_bundle_active(bundle_id)
        self.assertEqual(toggled_back, 1)

        # 7. Delete bundle
        deleted = database_service.delete_bundle(bundle_id)
        self.assertTrue(deleted)
        self.assertIsNone(database_service.get_bundle_by_id_or_slug(bundle_id))

    def test_api_bundles_endpoints(self):
        # 1. GET /api/bundles
        res = self.client.get("/api/bundles")
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertTrue(data.get("success"))
        self.assertIsInstance(data.get("bundles"), list)

        # 2. POST /api/bundles
        api_slug = "api-test-bundle-xyz"
        # Cleanup if exists
        old = database_service.get_bundle_by_id_or_slug(api_slug)
        if old:
            database_service.delete_bundle(old["id"])

        res_post = self.client.post("/api/bundles", json={
            "name": "API Test Bundle",
            "slug": api_slug,
            "icon": "🎁",
            "badge_text": "Exclusive",
            "description": "Created via REST API test",
            "price_monthly": 18.00,
            "price_yearly": 139.00,
            "daily_run_limit": 300,
            "is_active": True,
            "tool_ids": ["meta-tag-generator"]
        })
        self.assertEqual(res_post.status_code, 201)
        post_data = res_post.get_json()
        self.assertTrue(post_data.get("success"))
        created_id = post_data["bundle"]["id"]

        # 3. GET /api/bundles/<id>
        res_get = self.client.get(f"/api/bundles/{created_id}")
        self.assertEqual(res_get.status_code, 200)
        get_data = res_get.get_json()
        self.assertEqual(get_data["bundle"]["slug"], api_slug)

        # 4. PUT /api/bundles/<id>
        res_put = self.client.put(f"/api/bundles/{created_id}", json={
            "name": "API Test Bundle Modified",
            "price_monthly": 22.00,
            "tool_ids": ["meta-tag-generator", "robots-txt-generator"]
        })
        self.assertEqual(res_put.status_code, 200)
        put_data = res_put.get_json()
        self.assertEqual(put_data["bundle"]["name"], "API Test Bundle Modified")
        self.assertEqual(put_data["bundle"]["price_monthly"], 22.00)

        # 5. POST /api/bundles/<id>/toggle-active
        res_toggle = self.client.post(f"/api/bundles/{created_id}/toggle-active")
        self.assertEqual(res_toggle.status_code, 200)
        toggle_data = res_toggle.get_json()
        self.assertIn("is_active", toggle_data)

        # 6. DELETE /api/bundles/<id>
        res_del = self.client.delete(f"/api/bundles/{created_id}")
        self.assertEqual(res_del.status_code, 200)
        self.assertTrue(res_del.get_json().get("success"))

    def test_public_tool_page_renders_bundle_deal(self):
        # image-compressor is in Image Master Suite bundle
        res = self.client.get("/tool/image-compressor")
        self.assertEqual(res.status_code, 200)
        html = res.get_data(as_text=True)
        self.assertIn("Bundle &amp; Save", html)
        self.assertIn("Image Master Suite", html)

    def test_admin_tools_page_has_bundle_controls(self):
        with self.client.session_transaction() as sess:
            sess["user_id"] = "admin-1"
            sess["user_role"] = "superadmin"
            sess["user_name"] = "Admin User"

        res = self.client.get("/admin/tools")
        self.assertEqual(res.status_code, 200)
        html = res.get_data(as_text=True)
        self.assertIn("Tool Bundles &amp; Packages", html)
        self.assertIn("bundlesManagerModal", html)
        self.assertIn("bundleEditModal", html)
        self.assertIn("createBundleFromSelectedBtn", html)

if __name__ == "__main__":
    unittest.main()
