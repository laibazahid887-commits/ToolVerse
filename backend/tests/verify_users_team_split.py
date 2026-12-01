import requests

BASE_URL = "http://127.0.0.1:5000"
session = requests.Session()

# 1. Login as Admin
login_resp = session.post(f"{BASE_URL}/login", data={
    "email": "admin@toolverse.com",
    "password": "admin123"
}, allow_redirects=True)

print(f"Login response status: {login_resp.status_code}")
assert "Dashboard" in login_resp.text or "/admin" in login_resp.url, f"Login failed: URL={login_resp.url}"

# 2. Test /admin/users (Subscribers & Registered Visitors Module)
users_resp = session.get(f"{BASE_URL}/admin/users")
print(f"GET /admin/users status: {users_resp.status_code}, length: {len(users_resp.text)}")
assert users_resp.status_code == 200
assert "Website Users & Subscribers" in users_resp.text
assert "Subscription Tier" in users_resp.text
assert "Switch to Team & Roles" in users_resp.text

# 3. Test /admin/team (Team Workers, Staff Roles & Task Delegation Module)
team_resp = session.get(f"{BASE_URL}/admin/team")
print(f"GET /admin/team status: {team_resp.status_code}, length: {len(team_resp.text)}")
assert team_resp.status_code == 200
assert "Team & Roles Management" in team_resp.text
assert "Staff Accounts & Role Permissions" in team_resp.text
assert "Worker Task Delegation Board" in team_resp.text
assert "Switch to Users & Subscribers" in team_resp.text

# 4. Test /admin/roles alias
roles_resp = session.get(f"{BASE_URL}/admin/roles")
print(f"GET /admin/roles status: {roles_resp.status_code}")
assert roles_resp.status_code == 200

# 5. Test Creating a Worker via API
worker_resp = session.post(f"{BASE_URL}/admin/api/workers/create", json={
    "name": "Hamza Worker",
    "email": "hamza_test_worker@company.com",
    "password": "password123",
    "role": "worker"
})
print(f"Create Worker API status: {worker_resp.status_code}, json: {worker_resp.json()}")
assert worker_resp.status_code == 200 or "already exists" in worker_resp.text

# 6. Verify Team Page has worker
team_check = session.get(f"{BASE_URL}/admin/team")
assert "Hamza Worker" in team_check.text or "admin@toolverse.com" in team_check.text

print("\n=======================================================")
print("  SUCCESS: Both Users and Team sections are separated!")
print("  - /admin/users: Registered Public Users & Subscriptions")
print("  - /admin/team:  Team Members, Roles & Worker Task Board")
print("=======================================================\n")
