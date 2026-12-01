import io
import requests

BASE = "http://127.0.0.1:5000"

print("=" * 60)
print("TOOLVERSE MEDIA LIBRARY INTEGRATION & CRUD VERIFICATION")
print("=" * 60)

# 1. Test Unauthorized Access Protection
unauth_session = requests.Session()
r_unauth = unauth_session.get(f"{BASE}/admin/media", allow_redirects=False)
assert r_unauth.status_code in [302, 307], f"Expected 302 redirect for unauthenticated access, got {r_unauth.status_code}"
print(" [PASS] 1. Unauthorized access to /admin/media correctly blocked and redirected.")

# 2. Authenticate as Admin
admin_session = requests.Session()
r_login = admin_session.post(f"{BASE}/login", data={"email": "admin@toolverse.com", "password": "admin123"})
assert r_login.status_code in [200, 302], "Admin login failed"

# 3. Access Admin Media Library Page
r_media_page = admin_session.get(f"{BASE}/admin/media")
assert r_media_page.status_code == 200, f"Expected 200 on /admin/media, got {r_media_page.status_code}"
assert "Media Library & Digital Assets" in r_media_page.text, "Media library page header missing"
print(" [PASS] 2. Admin Media Library Page loaded successfully (200 OK).")

# 4. Check Media List JSON API
r_media_list = admin_session.get(f"{BASE}/admin/api/media/list")
assert r_media_list.status_code == 200, f"Expected 200 on /admin/api/media/list, got {r_media_list.status_code}"
list_data = r_media_list.json()
assert list_data.get("success") is True, "Media list API returned success=False"
print(f" [PASS] 3. Media List JSON API verified (Found {len(list_data.get('items', []))} indexed assets).")

# 5. Upload Test Media File
dummy_file = io.BytesIO(b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x06\x00\x00\x00\x1f\x15c4\x00\x00\x00\nIDATx\x9cc\x00\x01\x00\x00\x05\x00\x01\r\n-\xb4\x00\x00\x00\x00IEND\xaeB`\x82")
files = {"files[]": ("test_verification_banner.png", dummy_file, "image/png")}
data = {"folder": "Banners", "alt_text": "Automated Test Verification Banner"}

r_upload = admin_session.post(f"{BASE}/admin/api/media/upload", files=files, data=data)
assert r_upload.status_code == 200, f"Upload failed: {r_upload.text}"
upload_data = r_upload.json()
assert upload_data.get("success") is True, "Upload API success flag was not True"
assert len(upload_data.get("items", [])) == 1, "Expected 1 uploaded item"
uploaded_item = upload_data["items"][0]
uploaded_id = uploaded_item["id"]
print(f" [PASS] 4. File Upload API verified (Uploaded ID: {uploaded_id}, URL: {uploaded_item['file_url']}).")

# 6. Retrieve Single Asset Details
r_get = admin_session.get(f"{BASE}/admin/api/media/{uploaded_id}")
assert r_get.status_code == 200, f"Expected 200 for single asset fetch, got {r_get.status_code}"
asset_detail = r_get.json().get("media")
assert asset_detail["folder"] == "Banners", f"Folder mismatch: {asset_detail['folder']}"
print(" [PASS] 5. Single Asset Details Inspector API verified.")

# 7. Update Asset Metadata
r_update = admin_session.post(
    f"{BASE}/admin/api/media/{uploaded_id}",
    json={"alt_text": "Updated Alt Text for SEO", "caption": "Production test caption", "folder": "Marketing"}
)
assert r_update.status_code == 200, f"Metadata update failed: {r_update.text}"
print(" [PASS] 6. Media Metadata Update API verified.")

# 8. Test Multi-Upload & Batch Deletion
dummy1 = io.BytesIO(b"Hello doc 1")
dummy2 = io.BytesIO(b"Hello doc 2")
batch_files = [
    ("files[]", ("batch_test_1.txt", dummy1, "text/plain")),
    ("files[]", ("batch_test_2.txt", dummy2, "text/plain"))
]
r_batch_upload = admin_session.post(f"{BASE}/admin/api/media/upload", files=batch_files, data={"folder": "Docs"})
assert r_batch_upload.status_code == 200, f"Batch upload failed: {r_batch_upload.text}"
batch_items = r_batch_upload.json().get("items", [])
batch_ids = [item["id"] for item in batch_items] + [uploaded_id]

r_batch_del = admin_session.post(f"{BASE}/admin/api/media/batch-delete", json={"ids": batch_ids})
assert r_batch_del.status_code == 200, f"Batch delete failed: {r_batch_del.text}"
del_data = r_batch_del.json()
assert del_data.get("deleted_count") == len(batch_ids), "Batch delete count mismatch"
print(f" [PASS] 7. Multi-Upload and Batch Deletion verified ({del_data.get('deleted_count')} items cleaned up).")

print("=" * 60)
print("ALL MEDIA LIBRARY SUITE TESTS PASSED PERFECTLY!")
print("=" * 60)
