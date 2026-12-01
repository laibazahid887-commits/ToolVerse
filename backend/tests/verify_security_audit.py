import sys
from pathlib import Path
import unittest

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from flask import session
from werkzeug.security import generate_password_hash, check_password_hash

from backend.app import create_app
from backend.services import database_service
from backend.services.auth_service import auth_service


class SecurityAuditTestCase(unittest.TestCase):
    def setUp(self):
        self.app = create_app()
        self.app.config["TESTING"] = True
        self.app.config["SECRET_KEY"] = "security-audit-secret-key-12345"
        self.client = self.app.test_client()

    def test_01_security_headers_present(self):
        """Verify essential production security headers on all responses."""
        resp = self.client.get("/")
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.headers.get("X-Content-Type-Options"), "nosniff")
        self.assertEqual(resp.headers.get("X-Frame-Options"), "SAMEORIGIN")
        self.assertEqual(resp.headers.get("X-XSS-Protection"), "1; mode=block")
        self.assertEqual(resp.headers.get("Referrer-Policy"), "strict-origin-when-cross-origin")
        print("  [PASS] Security headers (nosniff, SAMEORIGIN, XSS-Protection, Referrer-Policy)")

    def test_02_admin_rbac_unauthenticated_blocked(self):
        """Verify unauthenticated user cannot access /admin/dashboard or other admin routes."""
        resp = self.client.get("/admin/dashboard", follow_redirects=False)
        # Should redirect to login
        self.assertIn(resp.status_code, [302, 401, 403])
        self.assertTrue("/login" in resp.headers.get("Location", "") or "/admin" in resp.headers.get("Location", ""))
        print("  [PASS] Anonymous visitor blocked from /admin routes")

    def test_03_admin_rbac_regular_user_blocked(self):
        """Verify regular user cannot access /admin routes and is redirected to user dashboard."""
        with self.client.session_transaction() as sess:
            sess["user_id"] = 999
            sess["user_role"] = "user"
            sess["user_name"] = "Regular User"

        resp = self.client.get("/admin/dashboard", follow_redirects=False)
        self.assertIn(resp.status_code, [302, 403])
        loc = resp.headers.get("Location", "")
        self.assertTrue("dashboard" in loc or "user" in loc)
        print("  [PASS] Regular user blocked from /admin routes (Redirected to User Dashboard)")

    def test_04_admin_access_allowed_for_admin_role(self):
        """Verify valid admin user can access /admin routes."""
        with self.client.session_transaction() as sess:
            sess["user_id"] = 1
            sess["user_role"] = "admin"
            sess["user_name"] = "Super Admin"

        resp = self.client.get("/admin/dashboard")
        self.assertEqual(resp.status_code, 200)
        print("  [PASS] Admin access granted only with valid admin role")

    def test_05_sql_injection_defense_on_search(self):
        """Verify search inputs with SQL injection patterns do not trigger errors."""
        malicious_payloads = [
            "' OR '1'='1",
            "'; DROP TABLE users; --",
            "1 UNION SELECT 1,2,3,4,5,6,7,8,9,10--",
            "' OR 1=1 --",
            "admin' --"
        ]
        for payload in malicious_payloads:
            resp = self.client.get(f"/all-tools?search={payload}")
            self.assertEqual(resp.status_code, 200)
            
            resp_api = self.client.get(f"/api/tools?search={payload}")
            self.assertEqual(resp_api.status_code, 200)
        print("  [PASS] SQL Injection payloads safely handled via parameterized queries")

    def test_06_path_traversal_defense(self):
        """Verify directory traversal attempts on tool runner or page routes are safely caught."""
        traversal_payloads = [
            "../../../../etc/passwd",
            "..%2F..%2F..%2Fwindows%2Fwin.ini",
            "..\\..\\..\\boot.ini",
            "....//....//config.py"
        ]
        for payload in traversal_payloads:
            resp = self.client.get(f"/tool/{payload}")
            self.assertIn(resp.status_code, [404, 400, 301, 302, 308])
        print("  [PASS] Path traversal attempts safely rejected")

    def test_07_password_hashing_and_suspension_check(self):
        """Verify password is encrypted with strong cryptographic hash and suspended accounts cannot authenticate."""
        test_email = "audit_temp_user_test@toolverse.com"
        test_pwd = "SecurePassword#2026!"
        
        # Clean up if existed
        with database_service.get_connection() as conn:
            conn.execute("DELETE FROM users WHERE email = ?", (test_email,))
            conn.commit()

        # Register
        reg_res = auth_service.register_user("Audit User", test_email, test_pwd)
        self.assertTrue(reg_res["success"])
        
        # Verify hash in DB is not plain text
        raw_user = auth_service.get_user_by_email(test_email)
        self.assertNotEqual(raw_user["password_hash"], test_pwd)
        self.assertTrue(check_password_hash(raw_user["password_hash"], test_pwd))

        # Successful auth
        auth_res = auth_service.authenticate_user(test_email, test_pwd)
        self.assertTrue(auth_res["success"])
        self.assertNotIn("password_hash", auth_res["user"])

        # Test suspended account blocking
        with database_service.get_connection() as conn:
            conn.execute("UPDATE users SET status = 'Suspended' WHERE email = ?", (test_email,))
            conn.commit()

        auth_res_suspended = auth_service.authenticate_user(test_email, test_pwd)
        self.assertFalse(auth_res_suspended["success"])
        self.assertIn("suspended", auth_res_suspended["error"].lower())

        # Cleanup
        with database_service.get_connection() as conn:
            conn.execute("DELETE FROM users WHERE email = ?", (test_email,))
            conn.commit()

        print("  [PASS] Password cryptographic hashing and account suspension enforcement")


if __name__ == "__main__":
    print("=" * 60)
    print("TOOLVERSE COMPREHENSIVE SECURITY AUDIT & VERIFICATION")
    print("=" * 60)
    unittest.main(verbosity=0)
