import io
import sys
import paramiko
from pathlib import Path

LOCAL_ROOT = Path(r"c:\Users\HP\OneDrive\Desktop\TOOLSHOPE\ToolVerse_Admin_Screens")

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

def run():
    vps_host = os.environ.get("VPS_HOST")
    vps_user = os.environ.get("VPS_USER", "root")
    vps_pass = os.environ.get("VPS_PASS")

    if not vps_host or not vps_pass:
        print("[INFO] VPS_HOST and VPS_PASS environment variables are not set. Skipping.")
        return

    print(f"Connecting to VPS {vps_host}...", flush=True)
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    ssh.connect(vps_host, username=vps_user, password=vps_pass, timeout=25)

    # 1. Install cryptography on VPS virtualenv for AES-256 PDF encryption (lock-pdf)
    print("Installing cryptography on VPS venv...", flush=True)
    stdin, stdout, stderr = ssh.exec_command("/var/www/toolverse/venv/bin/pip install 'cryptography>=3.1'")
    out = stdout.read().decode('utf-8')
    print(out.strip())

    # 2. Upload updated tool_dispatcher.py
    sftp = ssh.open_sftp()
    local_dispatcher = LOCAL_ROOT / "backend" / "services" / "tool_dispatcher.py"
    remote_dispatcher = "/var/www/toolverse/backend/services/tool_dispatcher.py"
    sftp.put(str(local_dispatcher), remote_dispatcher)
    sftp.close()
    print("[+] Updated tool_dispatcher.py uploaded to VPS.", flush=True)

    # 3. Restart systemd service
    print("Restarting toolverse.service...", flush=True)
    stdin, stdout, stderr = ssh.exec_command("systemctl restart toolverse.service")
    exit_code = stdout.channel.recv_exit_status()
    print(f"[+] Service restarted (code {exit_code}).", flush=True)

    # 4. Run the comprehensive 21-tool audit script on the VPS
    audit_script = """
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

# Authenticate test client with Pro / Admin session
with client.session_transaction() as sess:
    sess['user_id'] = 1
    sess['user_role'] = 'admin'
    sess['user_plan'] = 'Pro'

tools_dir = Path("/var/www/toolverse/tools")

# Locate sample files
sample_files = {}
for sf in ["sample_document.pdf", "sample_spreadsheet.xlsx", "sample_document.docx", "sample_presentation.pptx"]:
    for f in tools_dir.rglob(sf):
        if f.is_file() and f.stat().st_size > 0:
            sample_files[sf] = f
            break

print("Located sample files on VPS:")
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
print("\\n" + "="*85)
print(f"{'TOOL SLUG':<25} | {'ENDPOINT':<22} | {'STATUS':<15} | {'DETAILS'}")
print("="*85)

for slug, endpoint, file_field, sample_name, extra_data, mode in pdf_tools_test_configs:
    sample_path = sample_files.get(sample_name)
    if not sample_path or not sample_path.exists():
        results.append((slug, "FAIL: Missing sample"))
        print(f"{slug:<25} | {endpoint:<22} | {'FAIL':<15} | Missing sample file {sample_name}")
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
        "Referer": f"https://museaiseotools.com/tool/{slug}/",
        "X-Requested-With": "XMLHttpRequest"
    }

    try:
        resp = client.post(f"/tool/{slug}{endpoint}", data=data, headers=headers)
        if resp.status_code in (200, 201):
            detail = ""
            if resp.is_json:
                j = resp.get_json()
                detail = j.get('message') or f"file_id={j.get('file_id')}" or str(list(j.keys())[:3])
            elif resp.data:
                detail = f"Output bytes: {len(resp.data)}"
            results.append((slug, f"PASS (HTTP {resp.status_code})"))
            print(f"{slug:<25} | {endpoint:<22} | PASS ({resp.status_code})     | {detail[:42]}")
        else:
            err = resp.data.decode('utf-8', errors='ignore')[:100].strip()
            results.append((slug, f"FAIL HTTP {resp.status_code}"))
            print(f"{slug:<25} | {endpoint:<22} | FAIL ({resp.status_code})     | {err}")
    except Exception as e:
        results.append((slug, f"EXCEPTION"))
        print(f"{slug:<25} | {endpoint:<22} | EXCEPTION       | {str(e)[:50]}")

print("="*85)
passed = sum(1 for _, res in results if "PASS" in res)
print(f"FINAL AUDIT RESULT: {passed} / {len(results)} TOOLS PASSED ON LIVE VPS")
print("="*85)
"""
    print("\nExecuting live audit across all 21 tools on VPS...", flush=True)
    stdin, stdout, stderr = ssh.exec_command('/var/www/toolverse/venv/bin/python -')
    stdin.write(audit_script)
    stdin.close()
    
    out = stdout.read().decode('utf-8')
    err = stderr.read().decode('utf-8')
    print(out)
    if err:
        print("ERRORS:", err)
        
    ssh.close()

if __name__ == "__main__":
    run()
