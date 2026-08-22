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


class TestListUsers:
    def test_admin_can_list_users(self, client):
        token = _register_and_login(client, "admin@test.com", role="admin")
        resp = client.get("/api/v1/users", headers=_auth(token))
        assert resp.status_code == 200
        assert "data" in resp.get_json()
        assert "meta" in resp.get_json()

    def test_employee_cannot_list_users(self, client):
        token = _register_and_login(client, "emp@test.com")
        resp = client.get("/api/v1/users", headers=_auth(token))
        assert resp.status_code == 403

    def test_unauthenticated_cannot_list_users(self, client):
        resp = client.get("/api/v1/users")
        assert resp.status_code == 401


class TestGetUser:
    def test_user_can_view_own_profile(self, client):
        token = _register_and_login(client, "self@test.com")
        me = client.get("/api/v1/auth/me", headers=_auth(token))
        user_id = me.get_json()["data"]["id"]

        resp = client.get(f"/api/v1/users/{user_id}", headers=_auth(token))
        assert resp.status_code == 200

    def test_employee_cannot_view_other_profile(self, client):
        token1 = _register_and_login(client, "emp1@test.com")
        _register_and_login(client, "emp2@test.com")

        resp = client.get("/api/v1/users/9999", headers=_auth(token1))
        assert resp.status_code in (403, 404)


class TestUpdateRole:
    def test_admin_can_change_role(self, client):
        admin_token = _register_and_login(client, "admin2@test.com", role="admin")
        emp_token = _register_and_login(client, "emp3@test.com")

        me = client.get("/api/v1/auth/me", headers=_auth(emp_token))
        emp_id = me.get_json()["data"]["id"]

        resp = client.put(
            f"/api/v1/users/{emp_id}/role",
            json={"role": "manager"},
            headers=_auth(admin_token),
        )
        assert resp.status_code == 200
        assert resp.get_json()["data"]["role"] == "manager"

    def test_employee_cannot_change_role(self, client):
        admin_token = _register_and_login(client, "admin3@test.com", role="admin")
        emp_token = _register_and_login(client, "emp4@test.com")

        me = client.get("/api/v1/auth/me", headers=_auth(admin_token))
        admin_id = me.get_json()["data"]["id"]

        resp = client.put(
            f"/api/v1/users/{admin_id}/role",
            json={"role": "admin"},
            headers=_auth(emp_token),
        )
        assert resp.status_code == 403


class TestUpdateProfile:
    def test_user_can_update_own_profile(self, client):
        token = _register_and_login(client, "profile@test.com")
        resp = client.put(
            "/api/v1/users/me",
            json={"full_name": "Updated Name", "department": "Engineering"},
            headers=_auth(token),
        )
        assert resp.status_code == 200
        assert resp.get_json()["data"]["full_name"] == "Updated Name"
        assert resp.get_json()["data"]["department"] == "Engineering"
