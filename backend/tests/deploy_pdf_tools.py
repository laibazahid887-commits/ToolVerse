import io
import os
import tarfile
import sys
from pathlib import Path
import paramiko

LOCAL_ROOT = Path(__file__).resolve().parent.parent.parent
TOOLS_PDF_DIR = LOCAL_ROOT / "tools" / "Online PDF Tools"
REMOTE_ROOT = os.environ.get("REMOTE_ROOT", "/var/www/toolverse")

def collect_pdf_files():
    collected = []
    if not TOOLS_PDF_DIR.exists():
        return collected
    for p in TOOLS_PDF_DIR.rglob("*"):
        if p.is_file():
            parts = p.parts
            if "__pycache__" in parts or ".git" in parts:
                continue
            if ("temp_uploads" in parts or "temp_outputs" in parts) and p.name != ".gitkeep":
                continue
            rel_path = p.relative_to(LOCAL_ROOT).as_posix()
            collected.append((p, rel_path))
    return collected

def deploy_pdf_tools():
    vps_host = os.environ.get("VPS_HOST")
    vps_user = os.environ.get("VPS_USER", "root")
    vps_pass = os.environ.get("VPS_PASS")

    if not vps_host or not vps_pass:
        print("[INFO] VPS_HOST and VPS_PASS environment variables are not set. Aborting.")
        return False

    files = collect_pdf_files()
    print(f"Packaging {len(files)} PDF tool files into tarball...", flush=True)

    tar_stream = io.BytesIO()
    with tarfile.open(fileobj=tar_stream, mode="w:gz") as tar:
        for local_path, rel_path in files:
            tar.add(str(local_path), arcname=rel_path)

    tar_bytes = tar_stream.getvalue()
    tar_stream.seek(0)
    print(f"Compressed Tarball Size: {len(tar_bytes) / 1024 / 1024:.2f} MB. Uploading to VPS...", flush=True)

    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    ssh.connect(vps_host, username=vps_user, password=vps_pass, timeout=30)

    sftp = ssh.open_sftp()
    sftp.putfo(tar_stream, "/tmp/pdf_tools.tar.gz")
    sftp.close()
    print("[+] Tarball uploaded. Extracting on VPS...", flush=True)

    stdin, stdout, stderr = ssh.exec_command(f"tar -xzf /tmp/pdf_tools.tar.gz -C {REMOTE_ROOT} && rm -f /tmp/pdf_tools.tar.gz")
    exit_code = stdout.channel.recv_exit_status()
    if exit_code != 0:
        err = stderr.read().decode()
        print(f"[-] Extraction error: {err}", flush=True)
        ssh.close()
        return False
    print("[+] All PDF tools successfully extracted on VPS!", flush=True)

    print("Restarting service on VPS...", flush=True)
    stdin, stdout, stderr = ssh.exec_command("systemctl restart toolverse.service")
    stdout.channel.recv_exit_status()
    print("[+] Service restarted successfully!", flush=True)
    ssh.close()
    return True

if __name__ == "__main__":
    deploy_pdf_tools()
