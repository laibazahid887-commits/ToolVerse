import sys
import os
import io
import json
from pathlib import Path

LOCAL_ROOT = Path(r"c:\Users\HP\OneDrive\Desktop\TOOLSHOPE\ToolVerse_Admin_Screens")
sys.path.insert(0, str(LOCAL_ROOT))
os.environ['FLASK_ENV'] = 'development'

from backend.app import create_app

app = create_app()
client = app.test_client()

tools_dir = LOCAL_ROOT / "tools"

# Locate sample files
sample_files = {}
for sf in ["sample_document.pdf", "sample_spreadsheet.xlsx", "sample_document.docx", "sample_presentation.pptx"]:
    for f in tools_dir.rglob(sf):
        if f.is_file() and f.stat().st_size > 0:
            sample_files[sf] = f
            break

print("Located sample files:")
for k, v in sample_files.items():
    print(f"  {k}: {v} ({v.stat().st_size} bytes)")

pdf_tools_test_configs = [
    ("compress-pdf", "/api/compress", "file", "sample_document.pdf", {"level": "recommended"}, "single"),
    ("compress-pdf-to-100kb", "/api/compress", "file", "sample_document.pdf", {}, "single"),
    ("compress-pdf-to-150kb", "/api/compress", "file", "sample_document.pdf", {}, "single"),
    ("compress-pdf-to-1mb", "/api/compress", "file", "sample_document.pdf", {}, "single"),
    ("compress-pdf-to-200kb", "/api/compress", "file", "sample_document.pdf", {}, "single"),
    ("compress-pdf-to-2mb", "/api/compress", "file", "sample_document.pdf", {}, "single"),
    ("compress-pdf-to-300kb", "/api/compress", "file", "sample_document.pdf", {}, "single"),
    ("compress-pdf-to-500kb", "/api/compress", "file", "sample_document.pdf", {}, "single"),
    ("compress-pdf-to-50kb", "/api/compress", "file", "sample_document.pdf", {}, "single"),
    ("excel-to-pdf", "/api/convert", "file", "sample_spreadsheet.xlsx", {}, "single"),
    ("word-to-pdf", "/api/convert", "file", "sample_document.docx", {}, "single"),
    ("powerpoint-to-pdf", "/api/convert", "file", "sample_presentation.pptx", {}, "single"),
    ("pdf-to-jpg", "/api/convert", "file", "sample_document.pdf", {}, "single"),
    ("pdf-to-word", "/api/convert", "file", "sample_document.pdf", {}, "single"),
    ("pdf-to-zip", "/api/convert", "files", "sample_document.pdf", {}, "single"),
    ("resize-pdf-to-200kb", "/api/resize", "file", "sample_document.pdf", {}, "single"),
    ("lock-pdf", "/api/lock", "file", "sample_document.pdf", {"password": "testpassword123"}, "single"),
    ("split-pdf", "/api/upload-and-render", "file", "sample_document.pdf", {}, "single"),
    ("rotate-pdf", "/api/upload-and-render", "file", "sample_document.pdf", {}, "single"),
    ("unlock-pdf", "/api/check-lock", "file", "sample_document.pdf", {}, "single"),
    ("merge-pdf", "/api/inspect", "files", "sample_document.pdf", {}, "multi"),
]

results = []
print("\n" + "="*70)
print("AUDITING ALL 21 ONLINE PDF TOOLS LOCALLY")
print("="*70)

for slug, endpoint, file_field, sample_name, extra_data, mode in pdf_tools_test_configs:
    sample_path = sample_files.get(sample_name)
    if not sample_path or not sample_path.exists():
        results.append((slug, "FAILED: Sample file missing"))
        print(f"[-] {slug:25} | Missing sample file {sample_name}")
        continue

    file_bytes = sample_path.read_bytes()
    data = dict(extra_data)

    if mode == "multi":
        data[file_field] = [
            (io.BytesIO(file_bytes), f"part1_{sample_name}"),
            (io.BytesIO(file_bytes), f"part2_{sample_name}")
        ]
    else:
        data[file_field] = (io.BytesIO(file_bytes), sample_name)

    headers = {
        "Referer": f"http://localhost:5000/tool/{slug}/",
        "X-Requested-With": "XMLHttpRequest"
    }

    try:
        resp = client.post(f"/tool/{slug}{endpoint}", data=data, headers=headers)
        if resp.status_code in (200, 201):
            json_preview = ""
            if resp.is_json:
                j = resp.get_json()
                json_preview = f" (success={j.get('success', True)})"
            results.append((slug, f"SUCCESS (HTTP {resp.status_code})"))
            print(f"[+] {slug:25} | SUCCESS HTTP {resp.status_code}{json_preview}")
        else:
            err = resp.data.decode('utf-8', errors='ignore')[:120].strip()
            results.append((slug, f"FAIL HTTP {resp.status_code}: {err}"))
            print(f"[-] {slug:25} | FAIL HTTP {resp.status_code}: {err}")
    except Exception as e:
        results.append((slug, f"EXCEPTION: {str(e)}"))
        print(f"[!] {slug:25} | EXCEPTION: {e}")

print("\n" + "="*70)
passed = sum(1 for _, res in results if "SUCCESS" in res)
print(f"LOCAL AUDIT SUMMARY: {passed} / {len(results)} TOOLS PASSED")
print("="*70)
