import requests

BASE_URL = "http://127.0.0.1:5000"
session = requests.Session()

# 1. Login as Admin
login_resp = session.post(f"{BASE_URL}/login", data={
    "email": "admin@toolverse.com",
    "password": "admin123"
}, allow_redirects=True)

print(f"Login status: {login_resp.status_code}")

# 2. Test GET /admin/menus
menus_resp = session.get(f"{BASE_URL}/admin/menus")
print(f"GET /admin/menus status: {menus_resp.status_code}, length: {len(menus_resp.text)}")
assert menus_resp.status_code == 200
assert "Navigation Menus Studio" in menus_resp.text
assert "Header Main Navigation Menu" in menus_resp.text
assert "Footer Quick Links" in menus_resp.text
assert "Footer Legal & Policies" in menus_resp.text

# 3. Test Creating a New Menu Link via API
create_resp = session.post(f"{BASE_URL}/admin/api/menus/save", json={
    "title": "⚡ Special Tools Hub",
    "url": "/all-tools?category=development",
    "icon": "bolt",
    "placement": "header",
    "target": "_self",
    "is_active": 1
})
print(f"Create Menu Link API response: {create_resp.status_code}, {create_resp.json()}")
assert create_resp.status_code == 200
assert create_resp.json()["success"] is True
new_menu_id = create_resp.json()["id"]

# 4. Verify Public Header has the new menu link
home_resp = session.get(f"{BASE_URL}/")
assert "⚡ Special Tools Hub" in home_resp.text, "New menu link should appear on public homepage navbar"
print("  [OK] New menu link dynamically reflected on public homepage navbar!")

# 5. Toggle visibility to hidden
toggle_resp = session.post(f"{BASE_URL}/admin/api/menus/{new_menu_id}/toggle", json={"is_active": 0})
print(f"Toggle status response: {toggle_resp.status_code}, {toggle_resp.json()}")
assert toggle_resp.status_code == 200

# 6. Verify Public Header no longer shows the hidden link
home_hidden_resp = session.get(f"{BASE_URL}/")
assert "⚡ Special Tools Hub" not in home_hidden_resp.text, "Hidden menu link should not appear on public homepage navbar"
print("  [OK] Hidden menu link successfully removed from public homepage navbar!")

# 7. Delete the test menu link
del_resp = session.delete(f"{BASE_URL}/admin/api/menus/{new_menu_id}")
print(f"Delete menu link response: {del_resp.status_code}, {del_resp.json()}")
assert del_resp.status_code == 200

# 8. Test Reset Defaults
reset_resp = session.post(f"{BASE_URL}/admin/api/menus/reset-defaults")
print(f"Reset defaults response: {reset_resp.status_code}, {reset_resp.json()}")
assert reset_resp.status_code == 200

print("\n=======================================================")
print("  SUCCESS: Menu Builder Studio (/admin/menus) Verified!")
print("  - Admin Studio UI & APIs functioning seamlessly")
print("  - Public navbar & footer dynamically update in real-time")
print("=======================================================\n")
