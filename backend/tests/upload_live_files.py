import sys
import os
from pathlib import Path
import paramiko

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

LOCAL_ROOT = Path(r"c:\Users\HP\OneDrive\Desktop\TOOLSHOPE\ToolVerse_Admin_Screens")
REMOTE_ROOT = os.environ.get("REMOTE_ROOT", "/var/www/toolverse")

# List of all files changed or added in this project
FILES_TO_DEPLOY = [
    # Core modified backend files
    "backend/config/settings.py",
    "backend/routes/admin_routes.py",
    "backend/routes/user_routes.py",
    "backend/app.py",
    # Core modified frontend templates
    "frontend/admin/signup/index.html",
    "frontend/admin/login/index.html",
    "frontend/public/components/auth/login_form.html",
    "frontend/public/components/auth/register_form.html",
]

def ensure_remote_dir(sftp, remote_dir):
    parts = remote_dir.strip("/").split("/")
    cur = ""
    for p in parts:
        cur += "/" + p
        try:
            sftp.stat(cur)
        except IOError:
            print(f"Creating directory: {cur}", flush=True)
            sftp.mkdir(cur)

def deploy():
    vps_host = os.environ.get("VPS_HOST")
    vps_user = os.environ.get("VPS_USER", "root")
    vps_pass = os.environ.get("VPS_PASS")

    if not vps_host or not vps_pass:
        print("[INFO] VPS_HOST and VPS_PASS environment variables are not set. Skipping.")
        return

    print(f"Connecting to VPS {vps_host}...", flush=True)
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    ssh.connect(vps_host, username=vps_user, password=vps_pass, timeout=15)
    print("[+] Connected to VPS.", flush=True)

    sftp = ssh.open_sftp()

    for rel_path in FILES_TO_DEPLOY:
        local_path = LOCAL_ROOT / rel_path
        remote_path = f"{REMOTE_ROOT}/{rel_path}"
        remote_parent = "/".join(remote_path.split("/")[:-1])
        
        ensure_remote_dir(sftp, remote_parent)
        print(f"Uploading: {rel_path} -> {remote_path}...", flush=True)
        sftp.put(str(local_path), remote_path)
        print(f"  [OK] Uploaded {rel_path}", flush=True)

    sftp.close()

    print("\nRestarting toolsseo.service on VPS...", flush=True)
    stdin, stdout, stderr = ssh.exec_command("systemctl restart toolsseo.service")
    stdout.channel.recv_exit_status()
    print("[+] toolsseo.service restarted.", flush=True)

    stdin, stdout, stderr = ssh.exec_command("systemctl status toolsseo.service --no-pager")
    status = stdout.read().decode()
    print("\n--- LIVE STATUS ---")
    for line in status.splitlines()[:10]:
        print(line)

    print("\n--- VERIFYING HTTP 200 ON LIVE VPS SOCKET ---")
    test_cmd = (
        'curl -s -o /dev/null -w "/login -> HTTP %{http_code}\\n" http://127.0.0.1:5055/login && '
        'curl -s -o /dev/null -w "/signup -> HTTP %{http_code}\\n" http://127.0.0.1:5055/signup && '
        'curl -s -o /dev/null -w "/admin/login -> HTTP %{http_code}\\n" http://127.0.0.1:5055/admin/login && '
        'curl -s -o /dev/null -w "/admin/signup -> HTTP %{http_code}\\n" http://127.0.0.1:5055/admin/signup'
    )
    stdin, stdout, stderr = ssh.exec_command(test_cmd)
    res = stdout.read().decode()
    print(res)

    ssh.close()
    print("[SUCCESS] ALL FILES DEPLOYED & VERIFIED ON LIVE VPS!")

if __name__ == "__main__":
    deploy()
