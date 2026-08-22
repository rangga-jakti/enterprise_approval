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


def _create_and_submit(client, token):
    create = client.post("/api/v1/requests", json={
        "title": "Test Approval Request",
        "description": "Request untuk test approval workflow ini",
        "category": "procurement",
    }, headers=_auth(token))
    req_id = create.get_json()["data"]["id"]
    client.post(f"/api/v1/requests/{req_id}/submit", headers=_auth(token))
    return req_id


class TestApproveWorkflow:
    def test_full_approval_flow(self, client):
        emp = _register_and_login(client, "emp_flow@test.com")
        mgr = _register_and_login(client, "mgr_flow@test.com", role="manager")
        fin = _register_and_login(client, "fin_flow@test.com", role="finance")

        req_id = _create_and_submit(client, emp)

        # Manager approve → manager_review
        resp = client.post(f"/api/v1/requests/{req_id}/approve",
            json={"comment": "OK manager"}, headers=_auth(mgr))
        assert resp.status_code == 200
        assert resp.get_json()["data"]["request"]["status"] == "manager_review"

        # Finance approve → finance_review
        resp = client.post(f"/api/v1/requests/{req_id}/approve",
            json={"comment": "Finance review 1"}, headers=_auth(fin))
        assert resp.status_code == 200
        assert resp.get_json()["data"]["request"]["status"] == "finance_review"

        # Finance approve → approved
        resp = client.post(f"/api/v1/requests/{req_id}/approve",
            json={"comment": "Final OK"}, headers=_auth(fin))
        assert resp.status_code == 200
        assert resp.get_json()["data"]["request"]["status"] == "approved"

    def test_employee_cannot_approve(self, client):
        emp = _register_and_login(client, "emp_noapp@test.com")
        req_id = _create_and_submit(client, emp)
        resp = client.post(f"/api/v1/requests/{req_id}/approve",
            json={}, headers=_auth(emp))
        assert resp.status_code == 403

    def test_cannot_approve_own_request(self, client):
        mgr = _register_and_login(client, "mgr_self@test.com", role="manager")
        req_id = _create_and_submit(client, mgr)
        resp = client.post(f"/api/v1/requests/{req_id}/approve",
            json={}, headers=_auth(mgr))
        assert resp.status_code == 403

    def test_manager_cannot_approve_finance_stage(self, client):
        emp = _register_and_login(client, "emp_stage@test.com")
        mgr = _register_and_login(client, "mgr_stage@test.com", role="manager")
        _register_and_login(client, "fin_stage@test.com", role="finance")

        req_id = _create_and_submit(client, emp)

        # Manager approve dulu → manager_review
        client.post(f"/api/v1/requests/{req_id}/approve",
            json={"comment": "OK"}, headers=_auth(mgr))

        # Manager coba approve lagi di stage finance — harusnya 403
        resp = client.post(f"/api/v1/requests/{req_id}/approve",
            json={}, headers=_auth(mgr))
        assert resp.status_code == 403


class TestRejectWorkflow:
    def test_manager_can_reject(self, client):
        emp = _register_and_login(client, "emp_rej@test.com")
        mgr = _register_and_login(client, "mgr_rej@test.com", role="manager")

        req_id = _create_and_submit(client, emp)
        resp = client.post(f"/api/v1/requests/{req_id}/reject",
            json={"comment": "Budget tidak cukup"}, headers=_auth(mgr))
        assert resp.status_code == 200
        assert resp.get_json()["data"]["request"]["status"] == "rejected"

    def test_cannot_approve_rejected_request(self, client):
        emp = _register_and_login(client, "emp_rej2@test.com")
        mgr = _register_and_login(client, "mgr_rej2@test.com", role="manager")

        req_id = _create_and_submit(client, emp)

        # Reject dulu
        client.post(f"/api/v1/requests/{req_id}/reject",
            json={"comment": "Ditolak"}, headers=_auth(mgr))

        # Coba approve setelah rejected — harusnya 403
        resp = client.post(f"/api/v1/requests/{req_id}/approve",
            json={}, headers=_auth(mgr))
        assert resp.status_code == 403


class TestApprovalHistory:
    def test_get_history(self, client):
        emp = _register_and_login(client, "emp_hist@test.com")
        mgr = _register_and_login(client, "mgr_hist@test.com", role="manager")

        req_id = _create_and_submit(client, emp)
        client.post(f"/api/v1/requests/{req_id}/approve",
            json={"comment": "Approved"}, headers=_auth(mgr))

        resp = client.get(f"/api/v1/requests/{req_id}/approvals", headers=_auth(emp))
        assert resp.status_code == 200
        data = resp.get_json()["data"]
        assert len(data) == 1
        assert data[0]["action"] == "approve"
        assert data[0]["stage"] == "manager"
