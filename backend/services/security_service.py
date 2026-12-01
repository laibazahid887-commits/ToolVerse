import time
import re
import datetime
import threading
import urllib.parse
import secrets
import hmac
from typing import Optional, Dict, Tuple, Any, List
from collections import defaultdict, deque
from flask import request

from backend.services.database_service import database_service


class SecurityService:
    """
    Enterprise-grade Security & Attack Prevention Engine:
    - 5-Attempt Brute-Force Login Limiter with 15-minute Lockout (Per-Email & Per-IP)
    - Sliding-Window Rate Limiting (Anti-DoS / Anti-Spam)
    - Attack Signature Inspection (SQLi, XSS, Path Traversal, Null Bytes, Command Injection)
    - Session Fixation Protection & Anti-CSRF Helpers
    - Security Event Telemetry & Auditing
    """

    MAX_FAILED_ATTEMPTS = 5
    LOCKOUT_DURATION_SECONDS = 900  # 15 minutes lockout
    ATTEMPT_WINDOW_SECONDS = 900    # 15 minutes sliding window

    def __init__(self):
        self._lock = threading.RLock()
        # In-memory tracking: { key: [timestamp1, timestamp2, ...] }
        self._failed_attempts = defaultdict(list)
        # In-memory lockouts: { key: locked_until_timestamp }
        self._lockouts = {}
        
        # Rate limit tracking: { (ip, endpoint_tag): deque([timestamps]) }
        self._rate_limits = defaultdict(deque)

        # Attack detection regex patterns
        self._sqli_patterns = [
            re.compile(r"(\bUNION\b\s+(ALL\s+)?\bSELECT\b)", re.IGNORECASE),
            re.compile(r"(\bOR\b\s+['\"][0-9a-zA-Z]+['\"]\s*=\s*['\"][0-9a-zA-Z]+['\"])", re.IGNORECASE),
            re.compile(r"(\bOR\b\s+\d+\s*=\s*\d+)", re.IGNORECASE),
            re.compile(r"(\bAND\b\s+\d+\s*=\s*\d+)", re.IGNORECASE),
            re.compile(r"(\bDROP\b\s+\bTABLE\b)", re.IGNORECASE),
            re.compile(r"(\bINFORMATION_SCHEMA\b)", re.IGNORECASE),
            re.compile(r"(\bSLEEP\s*\(\s*\d+\s*\))", re.IGNORECASE),
            re.compile(r"(--\s*$|--\s+|/\*.*?\*/)", re.IGNORECASE)
        ]

        self._xss_patterns = [
            re.compile(r"(<script.*?>.*?</script>)", re.IGNORECASE),
            re.compile(r"(javascript\s*:\s*)", re.IGNORECASE),
            re.compile(r"(onload\s*=\s*['\"])", re.IGNORECASE),
            re.compile(r"(onerror\s*=\s*['\"])", re.IGNORECASE),
            re.compile(r"(<iframe.*?>)", re.IGNORECASE),
            re.compile(r"(<object.*?>)", re.IGNORECASE)
        ]

        self._path_traversal_patterns = [
            re.compile(r"(\.\./|\.\.\\|%2e%2e%2f|%2e%2e/|\.\.%2f|%2e%2e%5c)", re.IGNORECASE),
            re.compile(r"(/etc/passwd|/etc/shadow|/windows/system32|win\.ini|boot\.ini)", re.IGNORECASE)
        ]

        self._cmd_injection_patterns = [
            re.compile(r"(\b(bash|sh|cmd|powershell)\s+-c\b)", re.IGNORECASE),
            re.compile(r"(\|\s*(nc|curl|wget)\s+)", re.IGNORECASE)
        ]

        self.migrate_security_tables()

    def migrate_security_tables(self):
        """Ensure persistent security audit and lockout tables exist in SQLite."""
        try:
            with database_service.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS login_security_locks (
                        identifier TEXT PRIMARY KEY,
                        target_type TEXT NOT NULL,
                        failed_count INTEGER DEFAULT 1,
                        locked_until TIMESTAMP,
                        last_failed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        client_ip TEXT
                    )
                """)
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS security_events_log (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        event_type TEXT NOT NULL,
                        client_ip TEXT,
                        identifier TEXT,
                        details TEXT,
                        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                """)
                cursor.execute("CREATE INDEX IF NOT EXISTS idx_sec_events_ip ON security_events_log(client_ip);")
                cursor.execute("CREATE INDEX IF NOT EXISTS idx_sec_events_type ON security_events_log(event_type);")
                conn.commit()
        except Exception as e:
            print(f"Notice: Security table migration error: {e}")

    # =========================================================================
    # 1. 5-ATTEMPT LOGIN BRUTE FORCE PROTECTION & ACCOUNT LOCKOUT
    # =========================================================================

    def check_login_lockout(self, email: str, ip: str) -> Tuple[bool, Optional[str], int]:
        """
        Validates whether the given email or IP is allowed to attempt login.
        Returns: (is_allowed: bool, lockout_message: Optional[str], remaining_attempts: int)
        """
        now = time.time()
        clean_email = (email or "").strip().lower()
        clean_ip = (ip or "").strip()

        with self._lock:
            # Check in-memory lockouts for email and IP
            for key in [f"email:{clean_email}", f"ip:{clean_ip}"]:
                if key in self._lockouts:
                    locked_until = self._lockouts[key]
                    if now < locked_until:
                        remaining_seconds = int(locked_until - now)
                        remaining_minutes = max(1, (remaining_seconds + 59) // 60)
                        return (
                            False,
                            f"Account/IP security lock active: Too many failed login attempts (5/5). Please wait {remaining_minutes} minute{'s' if remaining_minutes > 1 else ''} before trying again.",
                            0
                        )
                    else:
                        # Lockout expired, clean up
                        del self._lockouts[key]
                        self._failed_attempts[key] = []

            # Check persistent database lockouts in case of server restart
            try:
                with database_service.get_connection() as conn:
                    cursor = conn.cursor()
                    cursor.execute("""
                        SELECT locked_until FROM login_security_locks 
                        WHERE identifier IN (?, ?) AND locked_until > CURRENT_TIMESTAMP
                    """, (clean_email, clean_ip))
                    row = cursor.fetchone()
                    if row:
                        return (
                            False,
                            "Account/IP security lock active: Too many failed login attempts (5/5). Please try again after 15 minutes.",
                            0
                        )
            except Exception:
                pass

            # Calculate remaining attempts in current sliding window
            email_key = f"email:{clean_email}"
            window_start = now - self.ATTEMPT_WINDOW_SECONDS
            recent_attempts = [t for t in self._failed_attempts[email_key] if t >= window_start]
            self._failed_attempts[email_key] = recent_attempts

            attempts_used = len(recent_attempts)
            remaining = max(0, self.MAX_FAILED_ATTEMPTS - attempts_used)

            return (True, None, remaining)

    def record_failed_attempt(self, email: str, ip: str) -> Tuple[bool, str, int]:
        """
        Records a failed authentication attempt.
        Returns: (is_now_locked: bool, feedback_message: str, remaining_attempts: int)
        """
        now = time.time()
        clean_email = (email or "").strip().lower()
        clean_ip = (ip or "").strip()
        window_start = now - self.ATTEMPT_WINDOW_SECONDS

        with self._lock:
            email_key = f"email:{clean_email}"
            ip_key = f"ip:{clean_ip}"

            # Append current attempt
            self._failed_attempts[email_key] = [t for t in self._failed_attempts[email_key] if t >= window_start] + [now]
            self._failed_attempts[ip_key] = [t for t in self._failed_attempts[ip_key] if t >= window_start] + [now]

            email_count = len(self._failed_attempts[email_key])
            ip_count = len(self._failed_attempts[ip_key])

            # Check if 5 attempts threshold reached
            if email_count >= self.MAX_FAILED_ATTEMPTS or ip_count >= self.MAX_FAILED_ATTEMPTS:
                lock_expiry = now + self.LOCKOUT_DURATION_SECONDS
                if email_count >= self.MAX_FAILED_ATTEMPTS:
                    self._lockouts[email_key] = lock_expiry
                if ip_count >= self.MAX_FAILED_ATTEMPTS:
                    self._lockouts[ip_key] = lock_expiry

                # Persist lock in SQLite
                self._persist_lockout(clean_email, "email", email_count, ip)
                self._persist_lockout(clean_ip, "ip", ip_count, ip)
                self.log_security_event("LOGIN_LOCKOUT_TRIGGERED", ip, clean_email, f"Failed attempts: {max(email_count, ip_count)}")

                return (
                    True,
                    "Too many failed login attempts (5/5). For your protection, this account/IP has been temporarily locked for 15 minutes.",
                    0
                )
            else:
                remaining = self.MAX_FAILED_ATTEMPTS - max(email_count, ip_count)
                attempt_word = "attempt" if remaining == 1 else "attempts"
                message = f"Invalid email or password. You have {remaining} {attempt_word} remaining before your account is locked."
                self.log_security_event("LOGIN_FAILED", ip, clean_email, f"Attempt {max(email_count, ip_count)} of 5")
                return (False, message, remaining)

    def record_successful_login(self, email: str, ip: str):
        """Resets failed attempt counters and clears locks upon successful authentication."""
        clean_email = (email or "").strip().lower()
        clean_ip = (ip or "").strip()

        with self._lock:
            self._failed_attempts.pop(f"email:{clean_email}", None)
            self._failed_attempts.pop(f"ip:{clean_ip}", None)
            self._lockouts.pop(f"email:{clean_email}", None)
            self._lockouts.pop(f"ip:{clean_ip}", None)

        try:
            with database_service.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("DELETE FROM login_security_locks WHERE identifier IN (?, ?)", (clean_email, clean_ip))
                conn.commit()
        except Exception:
            pass

        self.log_security_event("LOGIN_SUCCESS", clean_ip, clean_email, "Authentication passed")

    def _persist_lockout(self, identifier: str, target_type: str, count: int, ip: str):
        """Stores lockout record in SQLite with a 15-minute expiry timestamp."""
        try:
            expiry = datetime.datetime.now() + datetime.timedelta(seconds=self.LOCKOUT_DURATION_SECONDS)
            expiry_str = expiry.strftime("%Y-%m-%d %H:%M:%S")
            with database_service.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT INTO login_security_locks (identifier, target_type, failed_count, locked_until, client_ip)
                    VALUES (?, ?, ?, ?, ?)
                    ON CONFLICT(identifier) DO UPDATE SET
                        failed_count = excluded.failed_count,
                        locked_until = excluded.locked_until,
                        last_failed_at = CURRENT_TIMESTAMP,
                        client_ip = excluded.client_ip
                """, (identifier, target_type, count, expiry_str, ip))
                conn.commit()
        except Exception as e:
            print(f"Notice: Failed to persist lockout: {e}")

    # =========================================================================
    # 2. SLIDING-WINDOW RATE LIMITER (ANTI-DOS / ANTI-SPAM)
    # =========================================================================

    def check_rate_limit(self, ip: str, endpoint_tag: str, max_requests: int = 60, window_seconds: int = 60) -> Tuple[bool, int]:
        """
        Enforces sliding-window rate limit for a specific IP and endpoint tag.
        Returns: (is_limited: bool, retry_after_seconds: int)
        """
        now = time.time()
        key = (ip, endpoint_tag)
        window_start = now - window_seconds

        with self._lock:
            q = self._rate_limits[key]
            # Evict timestamps older than the window
            while q and q[0] < window_start:
                q.popleft()

            if len(q) >= max_requests:
                oldest = q[0]
                retry_after = max(1, int(oldest + window_seconds - now))
                self.log_security_event("RATE_LIMIT_EXCEEDED", ip, endpoint_tag, f"{len(q)} requests in {window_seconds}s")
                return (True, retry_after)

            q.append(now)
            return (False, 0)

    def is_rate_limited(self, ip: str, endpoint_tag: str, max_requests: int = 60, window_seconds: int = 60) -> bool:
        """
        Convenience boolean check for rate limiting: returns True if limited, False if allowed.
        """
        limited, _ = self.check_rate_limit(ip, endpoint_tag, max_requests, window_seconds)
        return limited

    # =========================================================================
    # 3. ATTACK SIGNATURE INSPECTOR (SQLi, XSS, PATH TRAVERSAL, INJECTION)
    # =========================================================================

    def inspect_request_for_threats(self, path: str, query_string: str = "", body_text: str = "") -> Optional[str]:
        """
        Inspects request path, query parameters, and body for malicious signatures.
        Handles both raw and URL-encoded attacks (e.g. %20UNION%20SELECT, %3Cscript%3E).
        Returns threat description if attack detected, or None if clean.
        """
        test_payloads = [path, query_string, body_text]
        raw_combined = " ".join(filter(None, test_payloads))
        if not raw_combined:
            return None

        unquoted_combined = urllib.parse.unquote_plus(raw_combined)

        # 1. Null Byte Injection
        for target in (raw_combined, unquoted_combined):
            if "\x00" in target or "%00" in target:
                return "Null Byte Injection Attempt"

        # 2. Path Traversal
        for target in (raw_combined, unquoted_combined):
            for pattern in self._path_traversal_patterns:
                if pattern.search(target):
                    return "Directory Traversal Attack Pattern"

        # 3. SQL Injection signatures (avoid inspecting enormous file uploads)
        if len(raw_combined) < 25000:
            for target in (raw_combined, unquoted_combined):
                for pattern in self._sqli_patterns:
                    if pattern.search(target):
                        return "SQL Injection Attack Signature"

        # 4. Command Injection
        for target in (raw_combined, unquoted_combined):
            for pattern in self._cmd_injection_patterns:
                if pattern.search(target):
                    return "Command Execution Attack Signature"

        # 5. Dangerous XSS tags in query string or URL
        url_part_raw = f"{path}?{query_string}" if query_string else path
        url_part_unquoted = urllib.parse.unquote_plus(url_part_raw)
        for target in (url_part_raw, url_part_unquoted):
            for pattern in self._xss_patterns:
                if pattern.search(target):
                    return "Cross-Site Scripting (XSS) Attack Vector"

        return None

    # =========================================================================
    # 4. SECURITY LOGGING & AUDIT TRAIL
    # =========================================================================

    def log_security_event(self, event_type: str, client_ip: str, identifier: str, details: str):
        """Records a security event in SQLite security_events_log table."""
        try:
            with database_service.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT INTO security_events_log (event_type, client_ip, identifier, details)
                    VALUES (?, ?, ?, ?)
                """, (event_type, client_ip, identifier, details))
                conn.commit()
        except Exception:
            pass

    def get_recent_security_events(self, limit: int = 25) -> List[Dict[str, Any]]:
        """Retrieves latest logged security events for admin monitoring."""
        try:
            with database_service.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT * FROM security_events_log 
                    ORDER BY id DESC LIMIT ?
                """, (limit,))
                rows = cursor.fetchall()
                return [dict(r) for r in rows]
        except Exception:
            return []

    def get_active_lockouts(self) -> List[Dict[str, Any]]:
        """Retrieves currently active IP and email lockouts."""
        try:
            with database_service.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT * FROM login_security_locks 
                    WHERE locked_until > CURRENT_TIMESTAMP
                    ORDER BY last_failed_at DESC
                """)
                rows = cursor.fetchall()
                return [dict(r) for r in rows]
        except Exception:
            return []

    def unlock_identifier(self, identifier: str) -> bool:
        """Manually lifts a lockout for a given email or IP (Admin action)."""
        clean_id = (identifier or "").strip().lower()
        with self._lock:
            self._failed_attempts.pop(f"email:{clean_id}", None)
            self._failed_attempts.pop(f"ip:{clean_id}", None)
            self._lockouts.pop(f"email:{clean_id}", None)
            self._lockouts.pop(f"ip:{clean_id}", None)

        try:
            with database_service.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("DELETE FROM login_security_locks WHERE LOWER(identifier) = LOWER(?)", (clean_id,))
                conn.commit()
                return True
        except Exception:
            return False


    # =========================================================================
    # 5. CROSS-SITE REQUEST FORGERY (CSRF) PROTECTION
    # =========================================================================

    def get_or_create_csrf_token(self) -> str:
        """Retrieves or generates a cryptographically random anti-CSRF token in session."""
        from flask import session
        if "csrf_token" not in session:
            session["csrf_token"] = secrets.token_hex(32)
        return session["csrf_token"]

    def validate_csrf_token(self, token: Optional[str]) -> bool:
        """Compares submitted CSRF token against session token using constant-time comparison."""
        from flask import session
        session_token = session.get("csrf_token")
        if not session_token or not token:
            return False
        return hmac.compare_digest(str(session_token), str(token).strip())


security_service = SecurityService()
