import pytest


class TestRegister:
    def test_register_success(self, client):
        resp = client.post("/api/v1/auth/register", json={
            "email": "budi@test.com",
            "password": "Password123",
            "full_name": "Budi Santoso",
        })
        assert resp.status_code == 201
        data = resp.get_json()
        assert data["success"] is True
        assert data["data"]["email"] == "budi@test.com"
        assert data["data"]["role"] == "employee"
        assert "password_hash" not in data["data"]

    def test_register_duplicate_email(self, client):
        payload = {"email": "dup@test.com", "password": "Password123", "full_name": "Dup"}
        client.post("/api/v1/auth/register", json=payload)
        resp = client.post("/api/v1/auth/register", json=payload)
        assert resp.status_code == 409

    def test_register_invalid_email(self, client):
        resp = client.post("/api/v1/auth/register", json={
            "email": "bukan-email", "password": "Password123", "full_name": "Test"
        })
        assert resp.status_code == 422

    def test_register_weak_password(self, client):
        resp = client.post("/api/v1/auth/register", json={
            "email": "test@test.com", "password": "abcdefgh", "full_name": "Test"
        })
        assert resp.status_code == 422

    def test_register_short_password(self, client):
        resp = client.post("/api/v1/auth/register", json={
            "email": "test@test.com", "password": "Ab1", "full_name": "Test"
        })
        assert resp.status_code == 422


class TestLogin:
    def test_login_success(self, client):
        client.post("/api/v1/auth/register", json={
            "email": "login@test.com", "password": "Password123", "full_name": "Login"
        })
        resp = client.post("/api/v1/auth/login", json={
            "email": "login@test.com", "password": "Password123"
        })
        assert resp.status_code == 200
        data = resp.get_json()["data"]
        assert "access_token" in data
        assert "refresh_token" in data
        assert data["token_type"] == "Bearer"

    def test_login_wrong_password(self, client):
        client.post("/api/v1/auth/register", json={
            "email": "wp@test.com", "password": "Password123", "full_name": "WP"
        })
        resp = client.post("/api/v1/auth/login", json={
            "email": "wp@test.com", "password": "WrongPass1"
        })
        assert resp.status_code == 401

    def test_login_nonexistent_user(self, client):
        resp = client.post("/api/v1/auth/login", json={
            "email": "ghost@test.com", "password": "Password123"
        })
        assert resp.status_code == 401


class TestMe:
    def test_me_authenticated(self, client):
        client.post("/api/v1/auth/register", json={
            "email": "me@test.com", "password": "Password123", "full_name": "Me"
        })
        login = client.post("/api/v1/auth/login", json={
            "email": "me@test.com", "password": "Password123"
        })
        token = login.get_json()["data"]["access_token"]
        resp = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
        assert resp.status_code == 200
        assert resp.get_json()["data"]["email"] == "me@test.com"

    def test_me_no_token(self, client):
        resp = client.get("/api/v1/auth/me")
        assert resp.status_code == 401


class TestLogout:
    def test_logout_success(self, client):
        client.post("/api/v1/auth/register", json={
            "email": "logout@test.com", "password": "Password123", "full_name": "Logout"
        })
        login = client.post("/api/v1/auth/login", json={
            "email": "logout@test.com", "password": "Password123"
        })
        token = login.get_json()["data"]["access_token"]

        resp = client.post("/api/v1/auth/logout", headers={"Authorization": f"Bearer {token}"})
        assert resp.status_code == 200
        assert resp.get_json()["success"] is True