import pytest


def _register_and_login(client, email, password="Password123", full_name="Test", role=None):
    payload = {"email": email, "password": password, "full_name": full_name}
    if role:
        payload["role"] = role
    client.post("/api/v1/auth/register", json=payload)
    resp = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    return resp.get_json()["data"]["access_token"]


def _auth(token):
    return {"Authorization": f"Bearer {token}"}


class TestDashboard:
    def test_admin_dashboard_structure(self, client):
        admin = _register_and_login(client, "dash_admin@test.com", role="admin")
        resp = client.get("/api/v1/dashboard", headers=_auth(admin))
        assert resp.status_code == 200
        data = resp.get_json()["data"]
        assert "summary" in data
        assert "by_status" in data
        assert "by_category" in data
        assert "recent_requests" in data
        assert "top_requesters" in data

    def test_admin_summary_keys(self, client):
        admin = _register_and_login(client, "dash_admin2@test.com", role="admin")
        resp = client.get("/api/v1/dashboard", headers=_auth(admin))
        summary = resp.get_json()["data"]["summary"]
        assert "total_requests" in summary
        assert "pending_approval" in summary
        assert "approved" in summary
        assert "rejected" in summary
        assert "total_users" in summary

    def test_employee_dashboard_structure(self, client):
        emp = _register_and_login(client, "dash_emp@test.com")
        resp = client.get("/api/v1/dashboard", headers=_auth(emp))
        assert resp.status_code == 200
        data = resp.get_json()["data"]
        assert "total" in data
        assert "by_status" in data
        assert "recent_requests" in data
        # Employee tidak dapat top_requesters
        assert "top_requesters" not in data

    def test_dashboard_requires_auth(self, client):
        resp = client.get("/api/v1/dashboard")
        assert resp.status_code == 401

    def test_employee_sees_own_stats_only(self, client):
        emp1 = _register_and_login(client, "dash_emp1@test.com")
        emp2 = _register_and_login(client, "dash_emp2@test.com")

        # emp1 buat 2 request
        for i in range(2):
            client.post("/api/v1/requests", json={
                "title": f"Request emp1 #{i+1}",
                "description": "Deskripsi request employee satu",
            }, headers=_auth(emp1))

        # emp2 dashboard harus total=0
        resp = client.get("/api/v1/dashboard", headers=_auth(emp2))
        assert resp.get_json()["data"]["total"] == 0

        # emp1 dashboard harus total=2
        resp = client.get("/api/v1/dashboard", headers=_auth(emp1))
        assert resp.get_json()["data"]["total"] == 2
