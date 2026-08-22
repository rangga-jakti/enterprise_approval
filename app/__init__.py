from flask import Flask
from config import config
from app.core.extensions import db, migrate, jwt, mail
from app.core.errors import register_error_handlers


def create_app(config_name="default"):
    flask_app = Flask(__name__)
    flask_app.config.from_object(config[config_name])

    _init_extensions(flask_app)
    _register_blueprints(flask_app)
    register_error_handlers(flask_app)

    return flask_app


def _init_extensions(flask_app):
    db.init_app(flask_app)
    migrate.init_app(flask_app, db)
    jwt.init_app(flask_app)
    mail.init_app(flask_app)
    _configure_jwt(flask_app)


def _configure_jwt(flask_app):
    from app.core.responses import unauthorized, forbidden

    @jwt.expired_token_loader
    def expired_token_callback(jwt_header, jwt_payload):
        return unauthorized("Token has expired")

    @jwt.invalid_token_loader
    def invalid_token_callback(error_string):
        return unauthorized("Invalid token")

    @jwt.unauthorized_loader
    def missing_token_callback(error_string):
        return unauthorized("Authorization token is required")

    @jwt.revoked_token_loader
    def revoked_token_callback(jwt_header, jwt_payload):
        return forbidden("Token has been revoked")

    @jwt.token_in_blocklist_loader
    def check_if_token_revoked(jwt_header, jwt_payload):
        from app.auth.token_service import is_token_blacklisted
        return is_token_blacklisted(jwt_payload["jti"])


def _register_blueprints(flask_app):
    from app.users.model import User          # noqa: F401
    from app.requests.model import Request    # noqa: F401
    from app.approvals.model import Approval  # noqa: F401
    from app.audit.model import AuditLog      # noqa: F401

    from app.health import health_bp
    flask_app.register_blueprint(health_bp)

    from app.auth import auth_bp
    flask_app.register_blueprint(auth_bp, url_prefix="/api/v1/auth")

    from app.users import users_bp
    flask_app.register_blueprint(users_bp, url_prefix="/api/v1/users")

    from app.requests import requests_bp
    flask_app.register_blueprint(requests_bp, url_prefix="/api/v1/requests")

    from app.approvals import approvals_bp
    flask_app.register_blueprint(approvals_bp, url_prefix="/api/v1/requests")

    from app.audit import audit_bp
    flask_app.register_blueprint(audit_bp, url_prefix="/api/v1/audit-logs")

    from app.dashboard import dashboard_bp
    flask_app.register_blueprint(dashboard_bp, url_prefix="/api/v1/dashboard")
