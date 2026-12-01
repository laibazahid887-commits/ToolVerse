import unittest
import sys
from pathlib import Path

# Add project root to sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from backend.services.menu_service import menu_service

class TestMenusComprehensive(unittest.TestCase):
    def setUp(self):
        menu_service.init_db()

    def test_01_default_menus_exist(self):
        all_menus = menu_service.get_all_menus()
        self.assertGreater(len(all_menus), 0, "Default menus should be populated")
        header_active = menu_service.get_menus_by_placement("header", only_active=True)
        self.assertGreater(len(header_active), 0, "Header active menus should exist")

    def test_02_create_and_edit_menu(self):
        # 1. Create
        create_data = {
            "title": "Test New Tool",
            "url": "/tools/test-new-tool",
            "icon": "star",
            "target": "_blank",
            "placement": "header",
            "is_active": 1
        }
        res = menu_service.save_menu_item(create_data)
        self.assertTrue(res.get("success"), "Menu creation should succeed")
        new_id = res.get("id")
        self.assertIsNotNone(new_id)

        # Verify created
        item = menu_service.get_menu_by_id(new_id)
        self.assertIsNotNone(item)
        self.assertEqual(item["title"], "Test New Tool")
        self.assertEqual(item["url"], "/tools/test-new-tool")
        self.assertEqual(item["icon"], "star")
        self.assertEqual(item["target"], "_blank")
        self.assertEqual(item["placement"], "header")
        self.assertEqual(item["is_active"], 1)

        # 2. Edit
        edit_data = {
            "id": new_id,
            "title": "Updated Tool Link",
            "url": "/tools/updated",
            "icon": "bolt",
            "target": "_self",
            "placement": "footer_quick",
            "is_active": 1
        }
        res_edit = menu_service.save_menu_item(edit_data)
        self.assertTrue(res_edit.get("success"), "Menu update should succeed")

        # Verify edited
        updated_item = menu_service.get_menu_by_id(new_id)
        self.assertEqual(updated_item["title"], "Updated Tool Link")
        self.assertEqual(updated_item["placement"], "footer_quick")
        self.assertEqual(updated_item["icon"], "bolt")

        # Cleanup test item
        menu_service.delete_menu_item(new_id)

    def test_03_toggle_hide_and_show(self):
        # Create test item
        res = menu_service.save_menu_item({
            "title": "Toggle Item",
            "url": "/toggle-test",
            "placement": "header",
            "is_active": 1
        })
        item_id = res["id"]

        # Initial active check
        active_list = menu_service.get_menus_by_placement("header", only_active=True)
        active_ids = [m["id"] for m in active_list]
        self.assertIn(item_id, active_ids, "Item should be active initially")

        # Toggle to Inactive (Hide)
        toggle_res = menu_service.toggle_menu_status(item_id)
        self.assertTrue(toggle_res)

        item = menu_service.get_menu_by_id(item_id)
        self.assertEqual(item["is_active"], 0, "Item should be hidden (is_active=0)")

        # Verify excluded from active public query
        active_list_hidden = menu_service.get_menus_by_placement("header", only_active=True)
        active_ids_hidden = [m["id"] for m in active_list_hidden]
        self.assertNotIn(item_id, active_ids_hidden, "Hidden item should NOT appear in public active query")

        # Toggle back to Active (Show)
        toggle_res2 = menu_service.toggle_menu_status(item_id)
        self.assertTrue(toggle_res2)

        item_active = menu_service.get_menu_by_id(item_id)
        self.assertEqual(item_active["is_active"], 1, "Item should be active again (is_active=1)")

        # Cleanup
        menu_service.delete_menu_item(item_id)

    def test_04_reorder_up_and_down(self):
        header_menus = menu_service.get_menus_by_placement("header", only_active=False)
        self.assertGreaterEqual(len(header_menus), 2, "Need at least 2 header items for reordering test")

        original_ids = [m["id"] for m in header_menus]
        
        # Swap first and second
        swapped_ids = list(original_ids)
        swapped_ids[0], swapped_ids[1] = swapped_ids[1], swapped_ids[0]

        reorder_res = menu_service.reorder_menus("header", swapped_ids)
        self.assertTrue(reorder_res, "Reorder should return True")

        # Fetch from DB and check sort order
        reordered_menus = menu_service.get_menus_by_placement("header", only_active=False)
        new_ids = [m["id"] for m in reordered_menus]
        self.assertEqual(new_ids[0], swapped_ids[0], "First item should be swapped item")
        self.assertEqual(new_ids[1], swapped_ids[1], "Second item should be swapped item")

        # Restore original order
        menu_service.reorder_menus("header", original_ids)

    def test_05_delete_item(self):
        res = menu_service.save_menu_item({
            "title": "Item To Delete",
            "url": "/delete-me",
            "placement": "header",
            "is_active": 1
        })
        item_id = res["id"]

        # Confirm existence
        self.assertIsNotNone(menu_service.get_menu_by_id(item_id))

        # Delete
        del_res = menu_service.delete_menu_item(item_id)
        self.assertTrue(del_res, "Deletion should succeed")

        # Confirm deleted
        self.assertIsNone(menu_service.get_menu_by_id(item_id), "Item should no longer exist in DB")

if __name__ == "__main__":
    unittest.main()
