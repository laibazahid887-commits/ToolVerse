import sys
import os
import io
from pathlib import Path

LOCAL_ROOT = Path(r"c:\Users\HP\OneDrive\Desktop\TOOLSHOPE\ToolVerse_Admin_Screens")
sys.path.insert(0, str(LOCAL_ROOT))
os.environ['FLASK_ENV'] = 'development'

from backend.app import create_app

app = create_app()
client = app.test_client()

sample_pdf = LOCAL_ROOT / "tools" / "Online PDF Tools" / "Compress PDF" / "assets" / "sample_document.pdf"
if not sample_pdf.exists():
    for p in LOCAL_ROOT.rglob("sample_document.pdf"):
        if p.is_file() and p.stat().st_size > 0:
            sample_pdf = p
            break

print("Using sample PDF:", sample_pdf, "Size:", sample_pdf.stat().st_size if sample_pdf.exists() else "Missing")

# Test 1: Compress PDF health
resp = client.get("/tool/compress-pdf/api/health")
print("Compress PDF health status:", resp.status_code, resp.get_json())

# Test 2: Compress PDF upload
file_bytes = sample_pdf.read_bytes()
data = {
    'file': (io.BytesIO(file_bytes), 'sample_document.pdf', 'application/pdf'),
    'level': 'recommended'
}
headers = {
    'Referer': 'http://localhost:5000/tool/compress-pdf/',
    'X-Requested-With': 'XMLHttpRequest'
}

resp = client.post("/tool/compress-pdf/api/compress", data=data, headers=headers)
print("Compress PDF post status:", resp.status_code)
print("Compress PDF response:", resp.get_json() if resp.is_json else resp.data[:200])
