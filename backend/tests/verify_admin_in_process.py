"""
In-process test suite for ToolVerse Admin Panel routes, APIs, and Special Tools.
Tests:
- Admin routes rendering (dashboard, tools, categories, pages, menus, users, team, blog, sitemap, code_injector, redirects, media, settings, seo)
- Special Tools APIs:
  - Tool execution (/api/tools/<id>/execute)
  - Tool SEO update (/api/seo/tools/<id>)
  - Tool SEO AI generate (/api/seo/tools/<id>/ai-generate)
  - Tool Bundles CRUD (/api/bundles)
  - Global SEO (/api/seo/global)
  - User creation (/admin/api/users)
  - Sitemap compilation & custom URLs (/admin/api/sitemap/...)
"""

import sys
from pathlib import Path
import json

# Ensure project root is in sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from backend.app import create_app
from backend.services import database_service

def run_tests():
    app = create_app()
    app.config["TESTING"] = True
    client = app.test_client()

    print("=" * 70)
    print("STARTING TOOLVERSE ADMIN IN-PROCESS AUDIT & SPECIAL TOOLS TESTS")
    print("=" * 70)

    # 1. Login as Admin
    with client.session_transaction() as sess:
        sess["user_id"] = 1
        sess["user_name"] = "Admin"
        sess["user_email"] = "admin@toolverse.com"
        sess["user_role"] = "admin"
        sess["logged_in"] = True

    print("\n[1] Testing Admin GET Page Renders...")
    routes_to_test = [
        "/admin/dashboard",
        "/admin/tools",
        "/admin/categories",
        "/admin/pages",
        "/admin/menus",
        "/admin/users",
        "/admin/team",
        "/admin/blog",
        "/admin/sitemap",
        "/admin/code-injector",
        "/admin/redirects",
        "/admin/media",
        "/admin/settings",
        "/admin/seo",
    ]

    for r in routes_to_test:
        resp = client.get(r, follow_redirects=True)
        assert resp.status_code == 200, f"Route {r} failed with status {resp.status_code}"
        print(f"  [+] {r} -> HTTP 200 OK")

    # 2. Testing Special Tools: Discovery & Registry
    print("\n[2] Testing Tool Registry & Discovery...")
    tools_resp = client.get("/api/tools")
    assert tools_resp.status_code == 200
    tools_json = tools_resp.get_json()
    tools = tools_json.get("data", {}).get("tools", [])
    assert len(tools) > 0, "No tools discovered in registry!"
    print(f"  [+] Registry populated with {len(tools)} tools.")
    sample_tool = tools[0]
    sample_id = sample_tool["id"]
    print(f"  [+] Sample tool selected: {sample_tool.get('name')} (ID: {sample_id})")

    # 3. Testing Special Tools: Tool Diagnostics Sandbox Execution
    print("\n[3] Testing Tool Diagnostics Execution Sandbox (/api/tools/<id>/execute)...")
    exec_resp = client.post(f"/api/tools/{sample_id}/execute", json={"action": "test", "text": "Hello Sandbox"})
    assert exec_resp.status_code == 200, f"Tool execution failed: {exec_resp.status_code}"
    exec_data = exec_resp.get_json()
    print(f"  [+] Execution response: {json.dumps(exec_data)[:100]}...")

    # 4. Testing Special Tools: AI SEO Generation
    print("\n[4] Testing Tool AI SEO Generation (/api/seo/tools/<id>/ai-generate)...")
    ai_seo_resp = client.post(f"/api/seo/tools/{sample_id}/ai-generate")
    assert ai_seo_resp.status_code == 200
    ai_seo_data = ai_seo_resp.get_json()
    assert ai_seo_data.get("success") is True
    print(f"  [+] AI SEO generated: {ai_seo_data.get('data', {}).get('seo_title', '')}")

    # 5. Testing Special Tools: Tool SEO Metadata Persistence
    print("\n[5] Testing Tool SEO Persistence (/api/seo/tools/<id>)...")
    seo_payload = {
        "seo_title": f"{sample_tool.get('name')} - Best Free Online Suite 2026",
        "meta_description": "Lightning fast and secure browser tool for web developers.",
        "meta_keywords": "developer, free, fast, toolverse",
        "canonical_url": f"https://toolverse.io/tool/{sample_tool.get('slug')}",
        "robots_meta": "index, follow"
    }
    save_seo_resp = client.post(f"/api/seo/tools/{sample_id}", json=seo_payload)
    assert save_seo_resp.status_code == 200
    assert save_seo_resp.get_json().get("success") is True
    print("  [+] Tool SEO metadata saved successfully.")

    # 6. Testing Special Tools: Bundles Manager
    print("\n[6] Testing Bundles Manager (/api/bundles)...")
    bundles_resp = client.get("/api/bundles")
    assert bundles_resp.status_code == 200
    bundles = bundles_resp.get_json().get("bundles", [])
    print(f"  [+] Bundles fetched: {len(bundles)} active bundles.")

    # Create a test bundle
    bundle_payload = {
        "name": "Audit Verification Bundle",
        "slug": "audit-verification-bundle",
        "description": "Automated test bundle created by in-process test suite",
        "icon": "inventory_2",
        "badge_text": "Special Offer",
        "price_monthly": 19.99,
        "price_yearly": 149.00,
        "daily_run_limit": 300,
        "is_active": True,
        "tool_ids": [sample_id]
    }
    create_b_resp = client.post("/api/bundles", json=bundle_payload)
    assert create_b_resp.status_code in (200, 201)
    b_data = create_b_resp.get_json()
    assert b_data.get("success") is True
    created_bundle_id = b_data.get("bundle", {}).get("id") or b_data.get("id")
    print(f"  [+] Bundle created: ID {created_bundle_id}")

    # Toggle bundle active
    if created_bundle_id:
        toggle_b_resp = client.post(f"/api/bundles/{created_bundle_id}/toggle-active")
        assert toggle_b_resp.status_code == 200
        print("  [+] Bundle active status toggled.")

        # Clean up test bundle
        del_b_resp = client.delete(f"/api/bundles/{created_bundle_id}")
        assert del_b_resp.status_code == 200
        print("  [+] Test bundle cleaned up.")

    # 7. Testing User Creation API
    print("\n[7] Testing User Account Creation (/admin/api/users)...")
    new_user_payload = {
        "name": "Verification User",
        "email": "verify_audit@toolverse.com",
        "password": "SecurePass123!",
        "role": "user",
        "plan": "Starter",
        "daily_limit": 50
    }
    create_u_resp = client.post("/admin/api/users", json=new_user_payload)
    assert create_u_resp.status_code in (200, 201)
    user_data = create_u_resp.get_json()
    assert user_data.get("success") is True
    created_user_id = user_data.get("user_id")
    print(f"  [+] User created: ID {created_user_id}")

    # Clean up test user
    if created_user_id:
        del_u_resp = client.delete(f"/admin/api/users/{created_user_id}")
        assert del_u_resp.status_code == 200
        print("  [+] Test user cleaned up.")

    # 8. Testing Sitemap APIs
    print("\n[8] Testing Sitemap Compilation & Custom URLs...")
    sitemap_compile_resp = client.post("/admin/api/sitemap/compile", json={"auto_ping": False})
    assert sitemap_compile_resp.status_code == 200
    print(f"  [+] Sitemap compiled successfully ({sitemap_compile_resp.get_json().get('metrics', {}).get('total_urls', 0)} URLs).")

    import time
    test_sitemap_url = f"/tools/audit-sample-{int(time.time())}"
    add_custom_resp = client.post("/admin/api/sitemap/custom", json={
        "url": test_sitemap_url,
        "title": "Audit Sample Tool",
        "priority": "0.9",
        "changefreq": "daily"
    })
    assert add_custom_resp.status_code == 200
    custom_entry_id = add_custom_resp.get_json().get("id")
    if custom_entry_id:
        client.delete(f"/admin/api/sitemap/custom/{custom_entry_id}")
    print("  [+] Custom sitemap URL added and cleaned up successfully.")

    # 9. Testing Global SEO API
    print("\n[9] Testing Global Website SEO (/api/seo/global)...")
    global_seo_payload = {
        "meta_title": "ToolVerse — 68+ Developer & Utility Tools Suite",
        "meta_description": "Online developer tools, image converters, and PDF tools.",
        "meta_keywords": "tools, developer, online",
        "site_tagline": "All-in-One Online Productivity Suite"
    }
    g_seo_resp = client.post("/api/seo/global", json=global_seo_payload)
    assert g_seo_resp.status_code == 200
    print("  [+] Global SEO settings updated.")

    print("\n" + "=" * 70)
    print("ALL IN-PROCESS ADMIN PANEL & SPECIAL TOOLS AUDIT TESTS PASSED 100%!")
    print("=" * 70)
    return True

if __name__ == "__main__":
    success = run_tests()
    if not success:
        sys.exit(1)
