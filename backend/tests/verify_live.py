import os
import paramiko

VPS_HOST = os.environ.get("VPS_HOST")
VPS_USER = os.environ.get("VPS_USER", "root")
VPS_PASS = os.environ.get("VPS_PASS")

if not VPS_HOST or not VPS_PASS:
    print("[INFO] VPS_HOST and VPS_PASS environment variables are not set. Skipping live test.")
    exit(0)

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect(VPS_HOST, username=VPS_USER, password=VPS_PASS, timeout=15)

endpoints = [
    "/",
    "/about",
    "/pricing",
    "/contact",
    "/all-tools",
    "/tool/age-calculator",
    "/tool/avif-to-jpg",
    "/admin/page-builder",
    "/admin/pages",
    "/admin/menus",
    "/admin/pricing",
    "/admin/seo"
]

print("--- VERIFYING LIVE ENDPOINTS ON VPS ---")
for ep in endpoints:
    stdin, stdout, stderr = ssh.exec_command(f'curl -s -o /dev/null -w "%{{http_code}}" http://127.0.0.1:5055{ep}')
    stdin.close()
    code = stdout.read().decode().strip()
    print(f"{ep} -> HTTP {code}")

ssh.close()
