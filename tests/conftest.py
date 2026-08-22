import pytest
import os
from unittest.mock import patch, MagicMock
from app import create_app
from app.core.extensions import db as _db


@pytest.fixture(scope="session")
def app():
    os.environ["FLASK_ENV"] = "testing"

    # Support dua environment: local Docker dan GitHub Actions
    if not os.environ.get("TEST_DATABASE_URL"):
        os.environ["TEST_DATABASE_URL"] = (
            "postgresql://postgres:postgres@db:5432/enterprise_approval_test"
        )

    flask_app = create_app("testing")
    yield flask_app


@pytest.fixture(scope="session")
def db(app):
    with app.app_context():
        yield _db


@pytest.fixture(scope="function")
def clean_db(db, app):
    yield
    with app.app_context():
        try:
            _db.session.rollback()
        except Exception:
            pass
        try:
            _db.session.execute(_db.text("DELETE FROM audit_logs"))
            _db.session.execute(_db.text("DELETE FROM approvals"))
            _db.session.execute(_db.text("DELETE FROM requests"))
            _db.session.execute(_db.text("DELETE FROM users"))
            _db.session.commit()
        except Exception:
            _db.session.rollback()


@pytest.fixture(scope="function")
def client(app, db, clean_db):
    # Mock Redis supaya tidak hang di environment yang tidak ada Redis
    # Di CI (GitHub Actions), Redis betulan ada tapi mock lebih reliable
    mock_redis = MagicMock()
    mock_redis.exists.return_value = 0
    mock_redis.setex.return_value = True

    with patch("app.auth.token_service.get_redis", return_value=mock_redis):
        yield app.test_client()
