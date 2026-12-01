import requests

BASE = "http://127.0.0.1:5000"

print("=" * 60)
print("TOOLVERSE PAGES DIRECTORY & PAGE BUILDER FLOW VERIFICATION")
print("=" * 60)

# 1. Login as Admin
session = requests.Session()
r_login = session.post(f"{BASE}/login", data={"email": "admin@toolverse.com", "password": "admin123"})
assert r_login.status_code in [200, 302], f"Admin login returned unexpected status: {r_login.status_code}"

# 2. Access /admin/pages (All Pages Directory)
r_pages = session.get(f"{BASE}/admin/pages")
assert r_pages.status_code == 200, f"Expected 200 on /admin/pages, got {r_pages.status_code}"
assert "Public Pages & CMS Manager" in r_pages.text, "Pages Directory title missing"
assert "/pricing" in r_pages.text, "Pricing page slug missing in table"
assert "/about" in r_pages.text, "About page slug missing in table"
print(" [PASS] 1. All Pages Directory (/admin/pages) loaded successfully with all CMS pages.")

# 3. Access /admin/page-builder and /admin/pages/edit/about (Visual Editor Studio)
r_builder = session.get(f"{BASE}/admin/page-builder?page=about")
assert r_builder.status_code == 200, f"Expected 200 on /admin/page-builder, got {r_builder.status_code}"
assert "All Pages" in r_builder.text, "Back to All Pages button missing"

r_edit_direct = session.get(f"{BASE}/admin/pages/edit/about")
assert r_edit_direct.status_code == 200, f"Expected 200 on /admin/pages/edit/about, got {r_edit_direct.status_code}"
print(" [PASS] 2. Visual Page Builder Editor (/admin/page-builder and /admin/pages/edit/<id>) verified.")

# 4. Test Quick Update API
r_quick = session.post(
    f"{BASE}/admin/api/pages/about/quick-update",
    json={
        "name": "About Us",
        "title": "About ToolVerse — Speed & Privacy Architecture",
        "hero_heading": "Engineered for Privacy & Speed",
        "meta_description": "Learn how ToolVerse was built to bring fast, privacy-first tools directly to developers and creators.",
        "status": "Published"
    }
)
assert r_quick.status_code == 200, f"Quick update failed: {r_quick.text}"
print(" [PASS] 3. Page Quick Settings Update API verified.")

# 5. Test Status Toggle API
r_toggle = session.post(f"{BASE}/admin/api/pages/about/toggle-status")
assert r_toggle.status_code == 200, f"Toggle status failed: {r_toggle.text}"
toggle_data = r_toggle.json()
assert "new_status" in toggle_data, "new_status missing from toggle response"

# Toggle back to Published
r_toggle_back = session.post(f"{BASE}/admin/api/pages/about/toggle-status")
assert r_toggle_back.status_code == 200
print(" [PASS] 4. Instant Status Toggle API verified.")

# 6. Test Create Custom Page and Delete Custom Page
r_create = session.post(
    f"{BASE}/admin/api/pages/create",
    json={
        "name": "Careers & Team",
        "slug": "/careers",
        "title": "Careers at ToolVerse — Build With Us",
        "meta_description": "Join our remote-first engineering team building the modern toolkit for web creators.",
        "status": "Published"
    }
)
assert r_create.status_code == 200, f"Page creation failed: {r_create.text}"
create_data = r_create.json()
created_id = create_data.get("page_id")
assert created_id is not None, "Created page_id missing"

# Delete the test custom page
r_del = session.delete(f"{BASE}/admin/api/pages/{created_id}")
assert r_del.status_code == 200, f"Page deletion failed: {r_del.text}"
print(" [PASS] 5. Custom Page Creation & Deletion APIs verified.")

print("=" * 60)
print("ALL PAGES DIRECTORY & BUILDER SUITE TESTS PASSED PERFECTLY!")
print("=" * 60)
