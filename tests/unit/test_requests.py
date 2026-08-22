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


class TestCreateRequest:
    def test_create_draft(self, client):
        token = _register_and_login(client, "req1@test.com")
        resp = client.post("/api/v1/requests", json={
            "title": "Pembelian Laptop",
            "description": "Butuh laptop baru untuk kerja remote",
            "category": "procurement",
            "amount": 15000000,
        }, headers=_auth(token))
        assert resp.status_code == 201
        data = resp.get_json()["data"]
        assert data["status"] == "draft"
        assert data["title"] == "Pembelian Laptop"

    def test_create_requires_auth(self, client):
        resp = client.post("/api/v1/requests", json={"title": "Test"})
        assert resp.status_code == 401

    def test_create_validates_title_length(self, client):
        token = _register_and_login(client, "req2@test.com")
        resp = client.post("/api/v1/requests", json={
            "title": "Ab",
            "description": "Valid description here",
        }, headers=_auth(token))
        assert resp.status_code == 422


class TestListRequests:
    def test_employee_sees_own_only(self, client):
        token1 = _register_and_login(client, "list1@test.com")
        token2 = _register_and_login(client, "list2@test.com")

        client.post("/api/v1/requests", json={
            "title": "Request User1",
            "description": "Deskripsi request dari user 1",
        }, headers=_auth(token1))

        resp = client.get("/api/v1/requests", headers=_auth(token2))
        assert resp.status_code == 200
        assert resp.get_json()["meta"]["total"] == 0

    def test_admin_sees_all(self, client):
        emp = _register_and_login(client, "list3@test.com")
        admin = _register_and_login(client, "listadmin@test.com", role="admin")

        client.post("/api/v1/requests", json={
            "title": "Request Karyawan",
            "description": "Deskripsi request karyawan biasa",
        }, headers=_auth(emp))

        resp = client.get("/api/v1/requests", headers=_auth(admin))
        assert resp.status_code == 200
        assert resp.get_json()["meta"]["total"] >= 1


class TestUpdateRequest:
    def test_edit_draft(self, client):
        token = _register_and_login(client, "edit1@test.com")
        create = client.post("/api/v1/requests", json={
            "title": "Judul Awal Ini",
            "description": "Deskripsi awal yang cukup panjang",
        }, headers=_auth(token))
        req_id = create.get_json()["data"]["id"]

        resp = client.put(f"/api/v1/requests/{req_id}", json={
            "title": "Judul Sudah Diupdate"
        }, headers=_auth(token))
        assert resp.status_code == 200
        assert resp.get_json()["data"]["title"] == "Judul Sudah Diupdate"

    def test_cannot_edit_others_request(self, client):
        token1 = _register_and_login(client, "edit2@test.com")
        token2 = _register_and_login(client, "edit3@test.com")

        create = client.post("/api/v1/requests", json={
            "title": "Request Milik User1",
            "description": "Deskripsi milik user satu ini",
        }, headers=_auth(token1))
        req_id = create.get_json()["data"]["id"]

        resp = client.put(f"/api/v1/requests/{req_id}", json={
            "title": "Coba Edit"
        }, headers=_auth(token2))
        assert resp.status_code == 403


class TestSubmitRequest:
    def test_submit_draft(self, client):
        token = _register_and_login(client, "sub1@test.com")
        create = client.post("/api/v1/requests", json={
            "title": "Request Submit",
            "description": "Ini akan disubmit ke approval workflow",
        }, headers=_auth(token))
        req_id = create.get_json()["data"]["id"]

        resp = client.post(f"/api/v1/requests/{req_id}/submit", headers=_auth(token))
        assert resp.status_code == 200
        assert resp.get_json()["data"]["status"] == "submitted"
        assert resp.get_json()["data"]["submitted_at"] is not None

    def test_cannot_edit_after_submit(self, client):
        token = _register_and_login(client, "sub2@test.com")
        create = client.post("/api/v1/requests", json={
            "title": "Request Submit Edit",
            "description": "Coba edit setelah submit ini",
        }, headers=_auth(token))
        req_id = create.get_json()["data"]["id"]
        client.post(f"/api/v1/requests/{req_id}/submit", headers=_auth(token))

        resp = client.put(f"/api/v1/requests/{req_id}", json={
            "title": "Edit Setelah Submit"
        }, headers=_auth(token))
        assert resp.status_code == 400


class TestCancelRequest:
    def test_cancel_draft(self, client):
        token = _register_and_login(client, "cancel1@test.com")
        create = client.post("/api/v1/requests", json={
            "title": "Request Dibatalkan",
            "description": "Ini akan di-cancel oleh requester sendiri",
        }, headers=_auth(token))
        req_id = create.get_json()["data"]["id"]

        resp = client.delete(f"/api/v1/requests/{req_id}", headers=_auth(token))
        assert resp.status_code == 200
        assert resp.get_json()["data"]["status"] == "cancelled"
