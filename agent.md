# VPS DEPLOYMENT & AGENT ACCESS SPECIFICATION (SANITIZED TEMPLATE)

This file provides architectural guidelines, service controls, and execution patterns for deploying and managing the **ToolVerse Platform**.

> [!IMPORTANT]
> **Live credentials have been removed for security.**
> Set credentials via secure environment variables (`VPS_HOST`, `VPS_PORT`, `VPS_USER`, `VPS_PASS`, etc.) or your CI/CD secrets manager.

---

## 1. Access Credentials Template

### Server (SSH / Remote Host):
| Parameter | Configuration / Env Var | Notes |
| :--- | :--- | :--- |
| **Server Host / IP** | `os.environ.get("VPS_HOST", "<YOUR_VPS_IP>")` | Target server hostname or IP |
| **SSH Port** | `os.environ.get("VPS_PORT", 22)` | Default OpenSSH |
| **SSH User** | `os.environ.get("VPS_USER", "<YOUR_SSH_USER>")` | SSH username |
| **SSH Password / Key** | `os.environ.get("VPS_PASS", "<YOUR_SSH_PASSWORD>")` | SSH key or password |
| **Production Domain** | `os.environ.get("PRODUCTION_DOMAIN", "<YOUR_DOMAIN>")` | Bound domain |
| **Internal Socket** | `127.0.0.1:5055` | Gunicorn WSGI Socket |

### ToolVerse Admin Panel:
| Parameter | Setting |
| :--- | :--- |
| **Admin Route** | `/admin` |
| **Access Control** | Direct access enabled |

---

## 2. Server Architecture & Paths

| Component | Default Path |
| :--- | :--- |
| **Project Root** | `/var/www/toolverse` |
| **Virtualenv Python** | `/var/www/toolverse/venv/bin/python3` |
| **Virtualenv Gunicorn** | `/var/www/toolverse/venv/bin/gunicorn` |
| **Flask Entrypoint** | `/var/www/toolverse/run.py` |
| **Backend Directory** | `/var/www/toolverse/backend` |
| **Frontend Directory** | `/var/www/toolverse/frontend` |
| **Tools Directory** | `/var/www/toolverse/tools` |
| **SQLite Database** | `/var/www/toolverse/backend/database/app.db` |
| **Systemd Service** | `/etc/systemd/system/toolverse.service` |

---

## 3. Service Management Commands (CLI / SSH)

### Restart Application:
```bash
systemctl restart toolverse.service
```

### Check Service Status:
```bash
systemctl status toolverse.service --no-pager
```

### View Live Gunicorn Error Logs:
```bash
journalctl -u toolverse.service -n 50 --no-pager
```

### Test Nginx and Reload:
```bash
nginx -t && systemctl reload nginx
```

---

## 4. Remote Deployment Patterns (Paramiko Example)

```python
import os
import paramiko

vps_host = os.environ.get("VPS_HOST")
vps_user = os.environ.get("VPS_USER", "root")
vps_pass = os.environ.get("VPS_PASS")

if not vps_host or not vps_pass:
    raise ValueError("VPS_HOST and VPS_PASS environment variables must be set.")

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect(vps_host, port=22, username=vps_user, password=vps_pass, timeout=15)

# Example: Check service status
stdin, stdout, stderr = ssh.exec_command('systemctl status toolverse.service --no-pager')
print(stdout.read().decode())
ssh.close()
```
