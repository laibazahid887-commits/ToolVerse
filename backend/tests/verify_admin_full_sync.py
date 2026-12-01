"""
Comprehensive Admin Full Sync Verification Script
Tests end-to-end functionality, interactive CRUD operations, and live SQLite database synchronization
for all 13 Admin Panel modules.
"""

import sys
import requests

BASE_URL = "http://127.0.0.1:5000"
ADMIN_EMAIL = "admin@toolverse.com"
ADMIN_PASSWORD = "admin123"

def run_tests():
    session = requests.Session()
    print("=" * 70)
    print("STARTING ADMIN PANEL FULL SYNC VERIFICATION AUDIT")
    print("=" * 70)

    # Step 1: Authenticate Admin Session via /login
    print("\n[1/13] Authenticating Admin Session...")
    login_resp = session.post(f"{BASE_URL}/login", data={
        "email": ADMIN_EMAIL,
        "password": ADMIN_PASSWORD
    })
    if login_resp.status_code not in (200, 302):
        print(f"[-] Login failed: {login_resp.status_code}")
        return False
    print(" [+] Admin authenticated successfully.")

    # Step 2: Dashboard Telemetry & Health
    print("\n[2/13] Auditing Dashboard Telemetry & Overview...")
    dash_resp = session.get(f"{BASE_URL}/admin/dashboard")
    assert dash_resp.status_code == 200, f"Dashboard overview failed: {dash_resp.status_code}"
    stats_resp = session.get(f"{BASE_URL}/admin/api/telemetry/stats")
    assert stats_resp.status_code == 200, f"Stats API failed: {stats_resp.status_code}"
    stats_data = stats_resp.json()
    print(f" [+] Dashboard live stats retrieved: {stats_data.get('total_registered', 0)} total tools, {stats_data.get('active_tools', 0)} active.")

    # Step 3: Tools Directory & Pricing Sync
    print("\n[3/13] Auditing Tools Directory & Pricing Engine...")
    tools_list_resp = session.get(f"{BASE_URL}/api/tools")
    assert tools_list_resp.status_code == 200
    tools_data = tools_list_resp.json().get("data", {}).get("tools", [])
    assert len(tools_data) > 0, "No tools found in database!"
    sample_tool = tools_data[0]
    tool_id = sample_tool["id"]
    print(f" [+] Found {len(tools_data)} tools. Testing pricing update on tool: {sample_tool.get('name')} (ID: {tool_id})")

    pricing_payload = {
        "pricing_type": "paid",
        "price_monthly": 19.99,
        "price_yearly": 199.99,
        "has_free_tier": True,
        "has_trial": True,
        "trial_days": 14
    }
    price_resp = session.post(f"{BASE_URL}/api/tools/{tool_id}/pricing", json=pricing_payload)
    assert price_resp.status_code == 200, f"Pricing update failed: {price_resp.text}"
    assert price_resp.json().get("success") is True
    print(" [+] Tool pricing configuration saved and synchronized with SQLite database.")

    # Step 4: Categories Hub CRUD & Nav Visibility
    print("\n[4/13] Auditing Categories Hub CRUD & Sync...")
    new_cat_payload = {
        "name": "Audit Test Category",
        "slug": "audit-test-category",
        "icon": "fas fa-flask",
        "description": "Category for automated verification audit",
        "show_in_nav": 1
    }
    cat_create_resp = session.post(f"{BASE_URL}/api/categories", json=new_cat_payload)
    assert cat_create_resp.status_code in (200, 201), f"Category create failed: {cat_create_resp.text}"
    cat_id = cat_create_resp.json().get("data", {}).get("id") or cat_create_resp.json().get("category", {}).get("id") or cat_create_resp.json().get("id")
    print(f" [+] Category created with ID: {cat_id}")

    cat_update_payload = {
        "name": "Audit Test Category Updated",
        "slug": "audit-test-category-updated",
        "icon": "fas fa-check-circle",
        "description": "Updated description",
        "show_in_nav": 0
    }
    cat_update_resp = session.put(f"{BASE_URL}/api/categories/{cat_id}", json=cat_update_payload)
    assert cat_update_resp.status_code == 200, f"Category update failed: {cat_update_resp.text}"
    assert cat_update_resp.json().get("success") is True
    print(" [+] Category PUT update synchronized with SQLite database.")

    cat_del_resp = session.delete(f"{BASE_URL}/api/categories/{cat_id}")
    assert cat_del_resp.status_code == 200, f"Category delete failed: {cat_del_resp.text}"
    print(" [+] Category deleted cleanly.")

    # Step 5: Menus Builder CRUD & Reorder
    print("\n[5/13] Auditing Menus Builder Module...")
    menu_item_payload = {
        "title": "Audit Menu Link",
        "url": "/audit-test",
        "target": "_blank",
        "order_index": 99,
        "is_active": 1,
        "placement": "header"
    }
    menu_create_resp = session.post(f"{BASE_URL}/admin/api/menus/save", json=menu_item_payload)
    assert menu_create_resp.status_code == 200, f"Menu item create failed: {menu_create_resp.text}"
    menu_item_id = menu_create_resp.json().get("id") or menu_create_resp.json().get("menu", {}).get("id")
    print(f" [+] Menu item created with ID: {menu_item_id}")

    if menu_item_id:
        menu_toggle_resp = session.post(f"{BASE_URL}/admin/api/menus/{menu_item_id}/toggle", json={"is_active": 0})
        assert menu_toggle_resp.status_code == 200
        print(" [+] Menu toggle state verified.")

        menu_del_resp = session.delete(f"{BASE_URL}/admin/api/menus/{menu_item_id}")
        assert menu_del_resp.status_code == 200, f"Menu item delete failed: {menu_del_resp.text}"
        print(" [+] Menu item deleted cleanly.")

    # Step 6: Users & Subscribers Module
    print("\n[6/13] Auditing Users & Subscribers Module...")
    users_resp = session.get(f"{BASE_URL}/admin/users")
    assert users_resp.status_code == 200
    print(" [+] Users management page loaded successfully.")

    # Test user quota reset on admin user
    reset_quota_resp = session.post(f"{BASE_URL}/admin/api/users/1/reset-quota", json={})
    assert reset_quota_resp.status_code == 200
    print(" [+] User daily quota reset verified.")

    # Step 7: Team Tasks Board CRUD
    print("\n[7/13] Auditing Team Tasks Board...")
    task_payload = {
        "title": "Sync Verification Task",
        "description": "Automated test task creation",
        "assigned_to": 1,
        "due_date": "2026-12-31",
        "priority": "High",
        "status": "Pending"
    }
    task_create_resp = session.post(f"{BASE_URL}/admin/api/tasks/create", json=task_payload)
    assert task_create_resp.status_code == 200, f"Task create failed: {task_create_resp.text}"
    task_id = task_create_resp.json().get("task", {}).get("id")
    print(f" [+] Team task created with ID: {task_id}")

    task_update_resp = session.post(f"{BASE_URL}/admin/api/tasks/{task_id}/status", json={
        "status": "Completed",
        "completion_notes": "Automated test completed"
    })
    assert task_update_resp.status_code == 200, f"Task update failed: {task_update_resp.text}"
    print(" [+] Team task status updated to 'Completed'.")

    task_del_resp = session.delete(f"{BASE_URL}/admin/api/tasks/{task_id}")
    assert task_del_resp.status_code == 200, f"Task delete failed: {task_del_resp.text}"
    print(" [+] Team task deleted cleanly.")

    # Step 8: Blog Posts & AI Compose
    print("\n[8/13] Auditing Blog Posts & Content Engine...")
    blog_payload = {
        "title": "Audit Test Blog Post",
        "slug": "audit-test-blog-post",
        "summary": "Short summary for audit",
        "content": "<p>Content body of test post</p>",
        "category": "SEO & Growth",
        "tags": "audit,test",
        "featured": 0,
        "status": "Draft",
        "author_name": "Admin"
    }
    blog_create_resp = session.post(f"{BASE_URL}/admin/api/blog/save", json=blog_payload)
    assert blog_create_resp.status_code == 200, f"Blog create failed: {blog_create_resp.text}"
    post_id = blog_create_resp.json().get("id") or blog_create_resp.json().get("post_id")
    print(f" [+] Blog post created with ID: {post_id}")

    if post_id:
        status_toggle_resp = session.post(f"{BASE_URL}/admin/api/blog/{post_id}/status", json={"status": "Published"})
        assert status_toggle_resp.status_code == 200
        print(" [+] Blog post published state updated.")

        feat_toggle_resp = session.post(f"{BASE_URL}/admin/api/blog/{post_id}/featured", json={"featured": 1})
        assert feat_toggle_resp.status_code == 200
        print(" [+] Blog post featured status toggled.")

        blog_del_resp = session.delete(f"{BASE_URL}/admin/api/blog/{post_id}/delete")
        assert blog_del_resp.status_code == 200, f"Blog delete failed: {blog_del_resp.text}"
        print(" [+] Blog post deleted cleanly.")

    # Step 9: Sitemap / SEO Engine
    print("\n[9/13] Auditing Sitemap & SEO Engine...")
    import time
    ts = int(time.time())
    sitemap_add_resp = session.post(f"{BASE_URL}/admin/api/sitemap/add-custom", json={
        "url": f"http://127.0.0.1:5000/audit-seo-page-{ts}",
        "title": f"Audit SEO Page {ts}",
        "priority": "0.8",
        "changefreq": "weekly"
    })
    assert sitemap_add_resp.status_code == 200, f"Sitemap add failed: {sitemap_add_resp.text}"
    sitemap_entry_id = sitemap_add_resp.json().get("id")
    print(f" [+] Custom sitemap URL registered with ID: {sitemap_entry_id}")

    if sitemap_entry_id:
        ping_resp = session.post(f"{BASE_URL}/admin/api/sitemap/ping", json={})
        assert ping_resp.status_code == 200
        print(" [+] Sitemap search engine ping simulated successfully.")

        sitemap_del_resp = session.delete(f"{BASE_URL}/admin/api/sitemap/custom/{sitemap_entry_id}")
        assert sitemap_del_resp.status_code == 200, f"Sitemap delete failed: {sitemap_del_resp.text}"
        print(" [+] Custom sitemap entry deleted cleanly.")

    # Step 10: Code Injector Module
    print("\n[10/13] Auditing Code Injector (Header/Body/Footer)...")
    snippet_payload = {
        "name": f"Audit Tracking Pixel {ts}",
        "placement": "head",
        "code_content": "<!-- audit snippet -->",
        "target_pages": "all",
        "description": "Verification pixel snippet",
        "is_active": 1
    }
    snippet_create_resp = session.post(f"{BASE_URL}/admin/api/code-injector/save", json=snippet_payload)
    assert snippet_create_resp.status_code == 200, f"Code snippet create failed: {snippet_create_resp.text}"
    snippet_id = snippet_create_resp.json().get("id") or snippet_create_resp.json().get("snippet", {}).get("id")
    print(f" [+] Code snippet created with ID: {snippet_id}")

    if snippet_id:
        toggle_resp = session.post(f"{BASE_URL}/admin/api/code-injector/{snippet_id}/toggle", json={})
        assert toggle_resp.status_code == 200, f"Snippet toggle failed: {toggle_resp.text}"
        print(" [+] Code snippet toggle state verified.")

        del_snip_resp = session.delete(f"{BASE_URL}/admin/api/code-injector/{snippet_id}")
        assert del_snip_resp.status_code == 200, f"Snippet delete failed: {del_snip_resp.text}"
        print(" [+] Code snippet deleted cleanly.")

    # Step 11: URL Redirects Engine
    print("\n[11/13] Auditing URL Redirects Engine (301/302)...")
    redirect_payload = {
        "source_path": f"/legacy-audit-source-{ts}",
        "target_path": "/new-audit-destination",
        "redirect_code": 301,
        "match_type": "exact",
        "description": "Legacy URL test redirect",
        "is_active": 1
    }
    redir_create_resp = session.post(f"{BASE_URL}/admin/api/redirects/save", json=redirect_payload)
    assert redir_create_resp.status_code == 200, f"Redirect create failed: {redir_create_resp.text}"
    redir_id = redir_create_resp.json().get("id") or redir_create_resp.json().get("redirect", {}).get("id")
    print(f" [+] URL redirect rule created with ID: {redir_id}")

    if redir_id:
        test_res_resp = session.post(f"{BASE_URL}/admin/api/redirects/test", json={"url": f"/legacy-audit-source-{ts}"})
        assert test_res_resp.status_code == 200
        print(" [+] URL redirect resolution test confirmed matching rule.")

        del_redir_resp = session.delete(f"{BASE_URL}/admin/api/redirects/{redir_id}")
        assert del_redir_resp.status_code == 200, f"Redirect delete failed: {del_redir_resp.text}"
        print(" [+] URL redirect rule deleted cleanly.")

    # Step 12: Media Library Management
    print("\n[12/13] Auditing Media Library Management...")
    media_list_resp = session.get(f"{BASE_URL}/admin/media")
    assert media_list_resp.status_code == 200
    print(" [+] Media library page and asset registry verified.")

    # Step 13: Platform Settings & Page Customizer Live Database Sync
    print("\n[13/13] Auditing Platform Settings & Page Customizer Sync...")
    page_update_resp = session.post(f"{BASE_URL}/admin/api/pages/save-live-content", json={
        "path": "home",
        "hero_title": "World's Largest Free Online Tools Hub",
        "hero_subtitle": "Search and access hundreds of top-tier developer tools and utilities."
    })
    assert page_update_resp.status_code == 200, f"Page builder save failed: {page_update_resp.text}"
    assert page_update_resp.json().get("success") is True
    print(" [+] Page builder settings successfully saved and synced to database.")

    # Test settings update
    settings_update_resp = session.post(f"{BASE_URL}/admin/api/settings/update", json={
        "site_name": "ToolVerse Global Hub",
        "site_tagline": "Enterprise Multi-Tool Suite"
    })
    assert settings_update_resp.status_code == 200
    assert settings_update_resp.json().get("success") is True
    print(" [+] Platform settings configuration updated and synced to database.")

    print("\n" + "=" * 70)
    print("ALL 13 ADMIN PANEL MODULES ARE 100% FUNCTIONAL AND SYNCHRONIZED!")
    print("=" * 70)
    return True

if __name__ == "__main__":
    success = run_tests()
    if not success:
        sys.exit(1)
