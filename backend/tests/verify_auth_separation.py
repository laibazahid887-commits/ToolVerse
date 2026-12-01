import sys
import os
from pathlib import Path

# Setup encoding & project path
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from backend.app import create_app
from backend.services.database_service import database_service
from backend.services.auth_service import auth_service

def get_token(client, page_url):
    client.get(page_url)
    with client.session_transaction() as sess:
        return sess.get("csrf_token")

def test_auth_separation():
    app = create_app()
    client = app.test_client()

    print("\n=======================================================")
    print("[*] RUNNING AUTH SEPARATION & TEAM ACCESS VERIFICATION")
    print("=======================================================\n")

    # 1. Test public /login and /signup GET routes
    print("[1] Testing Public Routes Availability...")
    res_login = client.get("/login")
    assert res_login.status_code == 200, f"Expected 200 for /login, got {res_login.status_code}"
    assert "Sign In" in res_login.get_data(as_text=True)

    res_signup = client.get("/signup")
    assert res_signup.status_code == 200, f"Expected 200 for /signup, got {res_signup.status_code}"
    assert "Create Free Account" in res_signup.get_data(as_text=True)

    res_register = client.get("/register")
    assert res_register.status_code == 200, f"Expected 200 for /register, got {res_register.status_code}"
    print("  [+] /login, /signup, and /register are working properly for public users.")

    # 2. Test Admin Portal Pages Availability
    print("\n[2] Testing Admin Portal Pages Availability...")
    res_admin_login = client.get("/admin/login")
    assert res_admin_login.status_code == 200, f"Expected 200 for /admin/login, got {res_admin_login.status_code}"
    assert "Staff Email" in res_admin_login.get_data(as_text=True)

    res_admin_signup = client.get("/admin/signup")
    assert res_admin_signup.status_code == 200, f"Expected 200 for /admin/signup, got {res_admin_signup.status_code}"
    assert "Team Security Key" in res_admin_signup.get_data(as_text=True)
    assert "Assigned Role" in res_admin_signup.get_data(as_text=True)
    print("  [+] /admin/login and /admin/signup are accessible and correctly structured.")

    # 3. Test Registering a Regular Public User
    print("\n[3] Testing Regular User Registration via /signup...")
    test_user_email = f"customer_{int(sys.version_info[0])}_test@example.com"
    with database_service.get_connection() as conn:
        conn.cursor().execute("DELETE FROM users WHERE email = ?", (test_user_email,))
        conn.commit()

    csrf = get_token(client, "/signup")
    res_reg_post = client.post("/signup", data={
        "csrf_token": csrf,
        "name": "Regular Customer",
        "email": test_user_email,
        "password": "Password123#",
        "terms": "on"
    }, follow_redirects=False)
    assert res_reg_post.status_code in [302, 200], f"Expected 302/200 for registration, got {res_reg_post.status_code}"

    created_user = auth_service.get_user_by_email(test_user_email)
    assert created_user is not None, "Customer account was not created!"
    assert created_user["role"] == "user", f"Expected role 'user', got {created_user['role']}"
    assert created_user["plan"] == "Free", f"Expected plan 'Free', got {created_user['plan']}"
    print(f"  [+] Regular customer successfully registered with role '{created_user['role']}' and plan '{created_user['plan']}'.")

    # 4. Strict Enforcement: Verify Ordinary User is BLOCKED from /admin/login
    print("\n[4] Testing Strict Role Restriction on /admin/login...")
    client.get("/logout")
    csrf = get_token(client, "/admin/login")
    res_block = client.post("/admin/login", data={
        "csrf_token": csrf,
        "email": test_user_email,
        "password": "Password123#"
    })
    block_html = res_block.get_data(as_text=True)
    assert "Access Restricted" in block_html or "administrative privileges" in block_html, f"Regular user was NOT blocked from admin login! Content: {block_html[:300]}"
    print("  [+] Ordinary user was STRICTLY BLOCKED from logging into /admin/login!")

    # 5. Verify Unauthenticated User cannot access /admin/dashboard
    print("\n[5] Testing /admin/dashboard protection...")
    client.get("/logout")
    res_dash = client.get("/admin/dashboard", follow_redirects=False)
    assert res_dash.status_code == 302, f"Expected redirect 302 for unauthenticated admin, got {res_dash.status_code}"
    print("  [+] Unauthenticated user redirected to /admin/login.")

    # 6. Test Team Staff Signup with INVALID key
    print("\n[6] Testing Staff Signup with Invalid Security Passcode...")
    staff_email = "test_staff_member@toolverse.com"
    with database_service.get_connection() as conn:
        conn.cursor().execute("DELETE FROM users WHERE email = ?", (staff_email,))
        conn.commit()

    csrf = get_token(client, "/admin/signup")
    res_fail_key = client.post("/admin/signup", data={
        "csrf_token": csrf,
        "name": "Fake Staff",
        "email": staff_email,
        "role": "manager",
        "invite_key": "WRONG_PASSCODE",
        "password": "Password123#",
        "confirm_password": "Password123#"
    })
    fail_html = res_fail_key.get_data(as_text=True)
    assert "Invalid Team Security Passcode" in fail_html, "Invalid key was not rejected!"
    print("  [+] Invalid security key was rejected with proper error message.")

    # 7. Test Team Staff Signup with VALID key TEAM2026
    print("\n[7] Testing Staff Signup with VALID Security Passcode (TEAM2026)...")
    csrf = get_token(client, "/admin/signup")
    res_valid_staff = client.post("/admin/signup", data={
        "csrf_token": csrf,
        "name": "Sarah Miller",
        "email": staff_email,
        "role": "manager",
        "invite_key": "TEAM2026",
        "password": "Password123#",
        "confirm_password": "Password123#"
    }, follow_redirects=False)
    assert res_valid_staff.status_code == 302, f"Expected 302 redirect after staff signup, got {res_valid_staff.status_code}"

    staff_user = auth_service.get_user_by_email(staff_email)
    assert staff_user is not None, "Staff account was not created!"
    assert staff_user["role"] == "manager", f"Expected role 'manager', got {staff_user['role']}"
    assert staff_user["plan"] == "Pro", f"Expected plan 'Pro', got {staff_user['plan']}"
    print(f"  [+] Staff account created successfully with role '{staff_user['role']}' and plan '{staff_user['plan']}'.")

    # 8. Test Logging In with the Newly Created Staff Account on /admin/login
    print("\n[8] Testing Staff Authentication on /admin/login...")
    client.get("/admin/logout")
    csrf = get_token(client, "/admin/login")
    res_staff_login = client.post("/admin/login", data={
        "csrf_token": csrf,
        "email": staff_email,
        "password": "Password123#"
    }, follow_redirects=False)
    assert res_staff_login.status_code == 302, f"Expected 302 redirect for staff login, got {res_staff_login.status_code}"
    assert "/admin/dashboard" in res_staff_login.headers.get("Location", "")
    print("  [+] Newly registered staff member successfully logged into /admin/dashboard!")

    # 9. Test Super Admin Login on /admin/login
    print("\n[9] Testing Super Admin Pre-authorized login...")
    client.get("/admin/logout")
    csrf = get_token(client, "/admin/login")
    res_super_admin = client.post("/admin/login", data={
        "csrf_token": csrf,
        "email": "admin@toolverse.com",
        "password": "admin123"
    }, follow_redirects=False)
    assert res_super_admin.status_code == 302
    assert "/admin/dashboard" in res_super_admin.headers.get("Location", "")
    print("  [+] Super Admin authenticated cleanly.")

    # Cleanup test data
    with database_service.get_connection() as conn:
        conn.cursor().execute("DELETE FROM users WHERE email IN (?, ?)", (test_user_email, staff_email))
        conn.commit()

    print("\n=======================================================")
    print("[SUCCESS] ALL 9 AUTH & TEAM PORTAL SEPARATION TESTS PASSED 100%!")
    print("=======================================================\n")

if __name__ == "__main__":
    test_auth_separation()
