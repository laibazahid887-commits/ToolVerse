import io
import json
import ssl
import urllib.request
import urllib.parse
from pathlib import Path
import paramiko

LOCAL_ROOT = Path(r"c:\Users\HP\OneDrive\Desktop\TOOLSHOPE\ToolVerse_Admin_Screens")

def run_vps_internal_tool_tests():
    vps_host = os.environ.get("VPS_HOST")
    vps_user = os.environ.get("VPS_USER", "root")
    vps_pass = os.environ.get("VPS_PASS")

    if not vps_host or not vps_pass:
        print("[INFO] VPS_HOST and VPS_PASS environment variables are not set. Skipping.")
        return

    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    ssh.connect(vps_host, username=vps_user, password=vps_pass, timeout=25)

    test_script = """
import sys
import os
import io
import json
from pathlib import Path

sys.path.insert(0, '/var/www/toolverse')
os.environ['FLASK_ENV'] = 'production'

from backend.app import create_app
from backend.services.database_service import database_service
from backend.services.tool_dispatcher import tool_dispatcher

app = create_app()
client = app.test_client()

pdf_tools = [
    ("compress-pdf", "/api/compress", "file", "sample_document.pdf", {"level": "recommended"}),
    ("compress-pdf-to-100kb", "/api/compress", "file", "sample_document.pdf", {}),
    ("compress-pdf-to-150kb", "/api/compress", "file", "sample_document.pdf", {}),
    ("compress-pdf-to-1mb", "/api/compress", "file", "sample_document.pdf", {}),
    ("compress-pdf-to-200kb", "/api/compress", "file", "sample_document.pdf", {}),
    ("compress-pdf-to-2mb", "/api/compress", "file", "sample_document.pdf", {}),
    ("compress-pdf-to-300kb", "/api/compress", "file", "sample_document.pdf", {}),
    ("compress-pdf-to-500kb", "/api/compress", "file", "sample_document.pdf", {}),
    ("compress-pdf-to-50kb", "/api/compress", "file", "sample_document.pdf", {}),
    ("excel-to-pdf", "/api/convert", "file", "sample_spreadsheet.xlsx", {}),
    ("word-to-pdf", "/api/convert", "file", "sample_document.docx", {}),
    ("powerpoint-to-pdf", "/api/convert", "file", "sample_presentation.pptx", {}),
    ("pdf-to-jpg", "/api/convert", "file", "sample_document.pdf", {}),
    ("pdf-to-word", "/api/convert", "file", "sample_document.pdf", {}),
    ("pdf-to-zip", "/api/convert", "file", "sample_document.pdf", {}),
    ("resize-pdf-to-200kb", "/api/resize", "file", "sample_document.pdf", {}),
    ("lock-pdf", "/api/lock", "file", "sample_document.pdf", {"password": "testpassword123"}),
    ("split-pdf", "/api/upload-and-render", "file", "sample_document.pdf", {}),
]

tools_dir = Path("/var/www/toolverse/tools")

# Locate sample files
sample_files = {}
for sf in ["sample_document.pdf", "sample_spreadsheet.xlsx", "sample_document.docx", "sample_presentation.pptx"]:
    for f in tools_dir.rglob(sf):
        if f.is_file() and f.stat().st_size > 0:
            sample_files[sf] = f
            break

print(f"Discovered sample files: {list(sample_files.keys())}")

results = []
for slug, endpoint, file_field, sample_name, extra_data in pdf_tools:
    sample_path = sample_files.get(sample_name)
    if not sample_path or not sample_path.exists():
        results.append((slug, "FAILED: Sample file missing"))
        print(f"[-] {slug}: Sample file {sample_name} missing")
        continue

    file_bytes = sample_path.read_bytes()
    data = dict(extra_data)
    data[file_field] = (io.BytesIO(file_bytes), sample_name)

    headers = {
        "Referer": f"https://museaiseotools.com/tool/{slug}/",
        "X-Requested-With": "XMLHttpRequest"
    }

    try:
        resp = client.post(f"/tool/{slug}{endpoint}", data=data, headers=headers, content_type="multipart/form-data")
        if resp.status_code in (200, 201):
            results.append((slug, f"SUCCESS (HTTP {resp.status_code})"))
            print(f"[+] {slug} -> SUCCESS (HTTP {resp.status_code})")
        else:
            # Fallback to direct /api/... with Referer
            resp2 = client.post(endpoint, data=data, headers=headers, content_type="multipart/form-data")
            if resp2.status_code in (200, 201):
                results.append((slug, f"SUCCESS via Referer (HTTP {resp2.status_code})"))
                print(f"[+] {slug} (via Referer) -> SUCCESS (HTTP {resp2.status_code})")
            else:
                err_text = resp.data.decode('utf-8', errors='ignore')[:150]
                results.append((slug, f"FAIL HTTP {resp.status_code}: {err_text}"))
                print(f"[-] {slug} -> FAIL HTTP {resp.status_code}: {err_text}")
    except Exception as e:
        import traceback
        traceback.print_exc()
        results.append((slug, f"EXCEPTION: {str(e)}"))
        print(f"[!] {slug} -> EXCEPTION: {e}")

print("\\n" + "="*50)
print(f"TOTAL AUDITED: {len(results)}")
success_count = sum(1 for _, s in results if "SUCCESS" in s)
print(f"PASSED: {success_count} / {len(results)}")
print("="*50)
"""
    stdin, stdout, stderr = ssh.exec_command('/var/www/toolverse/venv/bin/python -')
    stdin.write(test_script)
    stdin.close()
    
    out = stdout.read().decode('utf-8')
    err = stderr.read().decode('utf-8')
    print(out)
    if err:
        print("ERRORS:", err)
    ssh.close()

if __name__ == "__main__":
    run_vps_internal_tool_tests()
