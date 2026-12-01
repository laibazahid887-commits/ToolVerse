# ToolVerse Production Deployment & Cloudflare Security Guide

This guide details everything required to run ToolVerse in production with enterprise security, maximum DDoS resilience, and automated disaster recovery.

---

## 1. Production Environment Configuration (`.env`)

Before exposing the application to public traffic, update `.env`:

```env
# 1. Turn off Debug Mode
FLASK_DEBUG=0

# 2. Generate a Cryptographically Random Secret Key
# Run in terminal: python -c "import secrets; print(secrets.token_hex(32))"
SECRET_KEY=9f83a8b27f3c4e1a0b5d92e8174f8c6b2a319487c9d0e123456789abcdef0123

# 3. Enable Secure HTTPS Cookies
# Only set to 1 when your domain has active SSL/HTTPS (e.g. Cloudflare)
SESSION_COOKIE_SECURE=1

# 4. Configure Live SMTP Email Dispatch
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-company@gmail.com
SMTP_PASSWORD=your-app-specific-password
SMTP_USE_TLS=1
MAIL_DEFAULT_SENDER=ToolVerse Security <no-reply@yourdomain.com>
```

---

## 2. Production WSGI Server (Gunicorn / Waitress)

Do **NOT** use Flask's built-in dev server (`python run.py`) in production.

### On Linux / VPS (Ubuntu, Debian, CentOS):
Install Gunicorn:
```bash
pip install gunicorn
```
Run with 4 worker threads behind Nginx:
```bash
gunicorn -w 4 -b 127.0.0.1:5000 "backend.app:create_app()"
```

### On Windows Server:
Install Waitress:
```bash
pip install waitress
```
Run:
```bash
waitress-serve --listen=127.0.0.1:5000 --call "backend.app:create_app"
```

---

## 3. Cloudflare Setup & DDoS Protection

Cloudflare acts as a reverse proxy shield in front of your server:

```
User / Attacker ---> [ Cloudflare DDoS & WAF ] ---> [ Your Server (Nginx + ToolVerse) ]
```

### Step 1: Add Domain & Enable Proxy
1. Add your domain to Cloudflare (Free plan includes DDoS protection & CDN).
2. In Cloudflare **DNS Management**, ensure the `A` record for your domain has **Proxy status = Proxied (Orange Cloud)**.

### Step 2: Configure SSL/TLS Encryption
1. Go to **SSL/TLS** &rarr; Overview.
2. Select **Full (Strict)** if your origin server has an SSL certificate (Let's Encrypt), or **Full**.
3. Go to **Edge Certificates** &rarr; Toggle **Always Use HTTPS** to **ON**.
4. Set **Minimum TLS Version** to **TLS 1.2**.

### Step 3: Enable Cloudflare Web Application Firewall (WAF) & Bot Defense
1. Go to **Security** &rarr; **Bots** &rarr; Enable **Bot Fight Mode**.
2. Go to **Security** &rarr; **WAF** &rarr; Create Custom Rule:
   - Match: URI Path contains `/admin`
   - Action: **Managed Challenge** (forces CAPTCHA on automated admin scanning bots).

### Step 4: Real Client IP Restoration
ToolVerse automatically inspects `X-Forwarded-For` and client IP headers. When running behind Cloudflare with Nginx, add to your `nginx.conf`:
```nginx
set_real_ip_from 173.245.48.0/20;
set_real_ip_from 103.21.244.0/22;
set_real_ip_from 103.22.200.0/22;
set_real_ip_from 103.31.4.0/22;
set_real_ip_from 141.101.64.0/18;
set_real_ip_from 108.162.192.0/18;
set_real_ip_from 190.93.240.0/20;
set_real_ip_from 188.114.96.0/20;
set_real_ip_from 197.234.240.0/22;
set_real_ip_from 198.41.128.0/17;
set_real_ip_from 162.158.0.0/15;
set_real_ip_from 104.16.0.0/13;
set_real_ip_from 104.24.0.0/14;
set_real_ip_from 172.64.0.0/13;
set_real_ip_from 131.0.72.0/22;
real_ip_header CF-Connecting-IP;
```

---

## 4. Automated Database Backups & Recovery

- ToolVerse's [backup_service.py](file:///C:/Users/HP/OneDrive/Desktop/TOOLSHOPE/ToolVerse_Admin_Screens/backend/services/backup_service.py) automatically runs in the background.
- It takes daily atomic SQLite snapshots without locking active read/write requests.
- Backups are stored in `backend/database/backups/` as `backup_YYYYMMDD_HHMMSS.db`.
- The system automatically retains the last **14 backups** and prunes older archives.

### Manual Backup Creation via Python CLI:
```bash
python -c "from backend.services.backup_service import backup_service; ok, msg, path = backup_service.create_backup(); print(msg)"
```

### Database Disaster Recovery:
To restore from a backup:
1. Stop the application server.
2. Replace `backend/database/app.db` with your selected snapshot from `backend/database/backups/backup_YYYYMMDD_HHMMSS.db`.
3. Restart the application server.
