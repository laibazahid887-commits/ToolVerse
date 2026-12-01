import os
import paramiko
import urllib.request
import ssl
from pathlib import Path

LOCAL_ROOT = Path(__file__).resolve().parent.parent.parent
REMOTE_ROOT = os.environ.get("REMOTE_ROOT", "/var/www/toolverse")

def deploy_and_test():
    vps_host = os.environ.get("VPS_HOST")
    vps_user = os.environ.get("VPS_USER", "root")
    vps_pass = os.environ.get("VPS_PASS")

    if not vps_host or not vps_pass:
        print("[INFO] VPS_HOST and VPS_PASS environment variables are not set. Skipping deployment.")
        return

    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    ssh.connect(vps_host, username=vps_user, password=vps_pass, timeout=20)
    sftp = ssh.open_sftp()

    files_to_sync = [
        "backend/routes/user_routes.py",
        "frontend/public/tool_master_layout.html",
        "frontend/public/categories/category_detail.html",
        "frontend/static/js/tools.js"
    ]

    for rel_path in files_to_sync:
        local_p = LOCAL_ROOT / rel_path
        remote_p = f"{REMOTE_ROOT}/{rel_path.replace('\\', '/')}"
        print(f"Uploading {rel_path} -> {remote_p}...", flush=True)
        sftp.put(str(local_p), remote_p)

    sftp.close()

    print("Restarting service on VPS...", flush=True)
    stdin, stdout, stderr = ssh.exec_command("systemctl restart toolverse.service")
    stdout.channel.recv_exit_status()
    print("Service restarted!", flush=True)
    ssh.close()

    print("\n--- TESTING SAMPLE ENDPOINTS ---", flush=True)
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE

    sample_tests = [
        ("PDF Sample", "https://museai-tools.com/assets/sample_document.pdf"),
        ("Excel Sample", "https://museai-tools.com/assets/sample_spreadsheet.xlsx"),
        ("PowerPoint Sample", "https://museai-tools.com/assets/sample_presentation.pptx"),
        ("Word Sample", "https://museai-tools.com/assets/sample_document.docx"),
        ("Compress PDF Page", "https://museai-tools.com/tool/compress-pdf"),
        ("Excel To PDF Page", "https://museai-tools.com/tool/excel-to-pdf"),
        ("Word To PDF Page", "https://museai-tools.com/tool/word-to-pdf"),
        ("PDF To Word Page", "https://museai-tools.com/tool/pdf-to-word"),
        ("Lock PDF Page", "https://museai-tools.com/tool/lock-pdf"),
        ("Split PDF Page", "https://museai-tools.com/tool/split-pdf"),
    ]

    all_passed = True
    for label, url in sample_tests:
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            resp = urllib.request.urlopen(req, context=ctx, timeout=10)
            code = resp.getcode()
            content_length = len(resp.read())
            print(f"[OK] {label} ({url}) -> HTTP {code}, {content_length} bytes", flush=True)
        except Exception as e:
            all_passed = False
            print(f"[FAIL] {label} ({url}) -> Error: {e}", flush=True)

    if all_passed:
        print("\nALL SAMPLE ENDPOINTS ARE OPERATIONAL!", flush=True)
    else:
        print("\nSOME SAMPLES FAILED!", flush=True)

if __name__ == "__main__":
    deploy_and_test()
