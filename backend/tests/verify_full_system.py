import requests

BASE = "http://127.0.0.1:5000"
session = requests.Session()

# Login as admin
session.post(f"{BASE}/login", data={"email": "admin@toolverse.com", "password": "admin123"})

endpoints = [
    # Core Public pages
    "/",
    "/home",
    "/screens",
    "/all-tools",
    "/about",
    "/about.html",
    "/contact",
    "/contact.html",
    "/pricing",
    "/pricing.html",
    "/privacy",
    "/privacy.html",
    "/terms",
    "/terms.html",
    "/security",
    "/security.html",
    "/blog",
    "/blog.html",
    "/api-docs",
    "/sitemap.xml",
    "/robots.txt",
    "/dashboard",
    
    # Category Hubs
    "/category/development",
    "/category/pdf-tools",
    "/category/image-editing",
    "/category/calculators",
    
    # Admin Studio Pages
    "/admin",
    "/admin/dashboard",
    "/admin/tools",
    "/admin/categories",
    "/admin/pages",
    "/admin/page-builder",
    "/admin/menus",
    "/admin/users",
    "/admin/team",
    "/admin/roles",
    "/admin/blog",
    "/admin/sitemap",
    "/admin/code-injector",
    "/admin/redirects",
    "/admin/media",
    "/admin/settings"
]

print("Verifying all endpoints...")
failed = []
for ep in endpoints:
    try:
        r = session.get(f"{BASE}{ep}", allow_redirects=True)
        status = r.status_code
        if status == 200:
            print(f"  [OK] {ep:32} -> {status}")
        else:
            print(f"  [FAIL] {ep:32} -> {status}")
            failed.append((ep, status))
    except Exception as e:
        print(f"  [ERROR] {ep:32} -> {e}")
        failed.append((ep, str(e)))

print("\n" + "="*50)
if not failed:
    print(f"SUCCESS: ALL {len(endpoints)} CORE ENDPOINTS RETURN 200 OK!")
else:
    print(f"FAILED ENDPOINTS ({len(failed)}): {failed}")
print("="*50)
