import io
import os
import tarfile
import base64
import sys
from pathlib import Path
import paramiko

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

LOCAL_ROOT = Path(__file__).resolve().parent.parent.parent
REMOTE_ROOT = os.environ.get("REMOTE_ROOT", "/var/www/toolverse")

def get_all_deploy_files():
    files = []
    # Collect all backend python files
    for p in (LOCAL_ROOT / "backend").rglob("*.py"):
        files.append(p.relative_to(LOCAL_ROOT).as_posix())
    # Collect run.py
    if (LOCAL_ROOT / "run.py").exists():
        files.append("run.py")
    # Collect all frontend templates, css, js, json
    for ext in ["*.html", "*.js", "*.css", "*.json", "*.svg", "*.png", "*.jpg", "*.webp", "*.ico"]:
        for p in (LOCAL_ROOT / "frontend").rglob(ext):
            files.append(p.relative_to(LOCAL_ROOT).as_posix())
            
    return sorted(list(set(files)))

def deploy():
    vps_host = os.environ.get("VPS_HOST")
    vps_user = os.environ.get("VPS_USER", "root")
    vps_pass = os.environ.get("VPS_PASS")

    if not vps_host or not vps_pass:
        print("[INFO] VPS_HOST and VPS_PASS environment variables are not set. Aborting.")
        return

    files = get_all_deploy_files()
    print(f"Packaging {len(files)} files into compressed tarball...", flush=True)
    
    tar_stream = io.BytesIO()
    with tarfile.open(fileobj=tar_stream, mode="w:gz") as tar:
        for rel_path in files:
            local_path = LOCAL_ROOT / rel_path
            if local_path.exists() and local_path.is_file():
                tar.add(str(local_path), arcname=rel_path)
                
    tar_bytes = tar_stream.getvalue()
    tar_stream.seek(0)
    print(f"Tarball size: {len(tar_bytes) / 1024:.2f} KB. Uploading to VPS via SFTP...", flush=True)

    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    ssh.connect(vps_host, username=vps_user, password=vps_pass, timeout=20)
    
    sftp = ssh.open_sftp()
    sftp.putfo(tar_stream, "/tmp/deploy.tar.gz")
    sftp.close()
    print("[+] Tarball uploaded. Extracting on VPS...", flush=True)
    
    stdin, stdout, stderr = ssh.exec_command(f"tar -xzf /tmp/deploy.tar.gz -C {REMOTE_ROOT} && rm -f /tmp/deploy.tar.gz")
    stdin.close()
    exit_code = stdout.channel.recv_exit_status()
    if exit_code == 0:
        print("[+] All files extracted successfully on VPS!", flush=True)
    else:
        err = stderr.read().decode().strip()
        print(f"[-] Extraction error: {err}", flush=True)
        ssh.close()
        return

    print("Restarting service on VPS...", flush=True)
    stdin, stdout, stderr = ssh.exec_command("systemctl restart toolverse.service")
    stdin.close()
    stdout.channel.recv_exit_status()
    print("[+] Service restarted successfully on VPS!", flush=True)
    ssh.close()

if __name__ == "__main__":
    deploy()
