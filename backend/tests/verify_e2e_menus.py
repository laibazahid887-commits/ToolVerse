import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from backend.app import create_app
from backend.services.menu_service import menu_service

def verify_110_percent():
    app = create_app()
    client = app.test_client()

    print("========================================")
    print("STARTING 110% END-TO-END MENUS VERIFICATION")
    print("========================================")

    # 1. Admin login session
    with client.session_transaction() as sess:
        sess['user_id'] = 1
        sess['user_role'] = 'admin'

    # Step 1: Admin Menus Page Load
    res = client.get("/admin/menus")
    assert res.status_code == 200, f"Expected 200 on /admin/menus, got {res.status_code}"
    print("[PASS] Step 1: /admin/menus renders 200 OK")

    # Step 2: Create Menu Link via REST API
    payload = {
        "title": "E2E Test Link",
        "url": "/e2e-test",
        "icon": "verified",
        "placement": "header",
        "target": "_blank",
        "is_active": "1"
    }
    res = client.post("/admin/api/menus/save", json=payload)
    assert res.status_code == 200 and res.json.get("success"), f"Save failed: {res.json}"
    new_id = res.json.get("id")
    print(f"[PASS] Step 2: New Link created in DB with ID={new_id}")

    # Step 3: Verify Link shows up in Public Header
    res = client.get("/")
    assert res.status_code == 200
    assert "E2E Test Link" in res.get_data(as_text=True), "Created link must appear on public homepage header"
    print("[PASS] Step 3: Link is LIVE and visible on Public Website Header")

    # Step 4: Toggle Visibility (Hide)
    res = client.post(f"/admin/api/menus/{new_id}/toggle")
    assert res.status_code == 200 and res.json.get("success"), "Toggle failed"
    print("[PASS] Step 4: Link toggled to HIDDEN in DB")

    # Step 5: Verify Link is NOT in Public Header anymore
    res = client.get("/")
    assert "E2E Test Link" not in res.get_data(as_text=True), "Hidden link must NOT appear on public site"
    print("[PASS] Step 5: Link verified GONE from public site while hidden")

    # Step 6: Reorder items
    header_items = menu_service.get_menus_by_placement("header", only_active=False)
    ids = [m["id"] for m in header_items]
    reversed_ids = list(reversed(ids))
    res = client.post("/admin/api/menus/reorder", json={"placement": "header", "ordered_ids": reversed_ids})
    assert res.status_code == 200 and res.json.get("success"), "Reorder failed"
    
    # Check DB order
    after_reorder = menu_service.get_menus_by_placement("header", only_active=False)
    assert [m["id"] for m in after_reorder] == reversed_ids, "DB sort order mismatch"
    print("[PASS] Step 6: Reordering (Up/Down/Drag) saved and verified in DB")

    # Restore original order
    menu_service.reorder_menus("header", ids)

    # Step 7: Delete Menu Item
    res = client.delete(f"/admin/api/menus/{new_id}")
    assert res.status_code == 200 and res.json.get("success"), "Delete failed"
    assert menu_service.get_menu_by_id(new_id) is None, "Item still exists in DB after deletion"
    print("[PASS] Step 7: Link permanently DELETED from DB and cleaned up")

    print("\n========================================")
    print("110% GUARANTEE: ALL 7/7 OPERATIONS PASS!")
    print("========================================")

if __name__ == "__main__":
    verify_110_percent()
