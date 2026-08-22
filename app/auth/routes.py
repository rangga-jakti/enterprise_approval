from flask import Blueprint, request
from flask_jwt_extended import (
    create_access_token,
    create_refresh_token,
    jwt_required,
    get_jwt,
    get_jwt_identity,
    get_current_user,
)
from marshmallow import ValidationError

from app.core.responses import success, created, error, unauthorized, validation_error
from app.core.extensions import db
from app.users.model import User, UserRole
from app.auth.schemas import RegisterSchema, LoginSchema
from app.auth.token_service import blacklist_token, is_token_blacklisted

auth_bp = Blueprint("auth", __name__)

register_schema = RegisterSchema()
login_schema = LoginSchema()


@auth_bp.post("/register")
def register():
    """
    Register user baru.
    Role default: employee.
    Hanya admin yang bisa buat role selain employee (dicek di sini).
    """
    try:
        data = register_schema.load(request.get_json() or {})
    except ValidationError as e:
        return validation_error(e.messages)

    # Cek email sudah dipakai
    if User.query.filter_by(email=data["email"]).first():
        return error("Email already registered", 409)

    # Buat user
    user = User(
        email=data["email"],
        full_name=data["full_name"],
        role=UserRole(data.get("role", UserRole.EMPLOYEE.value)),
        department=data.get("department"),
    )
    user.set_password(data["password"])

    db.session.add(user)
    db.session.commit()

    return created(user.to_dict(), "User registered successfully")


@auth_bp.post("/login")
def login():
    """Login dan dapatkan access + refresh token."""
    try:
        data = login_schema.load(request.get_json() or {})
    except ValidationError as e:
        return validation_error(e.messages)

    user = User.query.filter_by(email=data["email"]).first()

    if not user or not user.check_password(data["password"]):
        return unauthorized("Invalid email or password")

    if not user.is_active:
        return unauthorized("Account is inactive")

    access_token = create_access_token(identity=str(user.id))
    refresh_token = create_refresh_token(identity=str(user.id))

    return success(
        {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "Bearer",
            "user": user.to_dict(),
        },
        "Login successful",
    )


@auth_bp.post("/logout")
@jwt_required()
def logout():
    """
    Logout — blacklist access token saat ini ke Redis.
    Client juga harus buang refresh token dari sisi mereka.
    """
    jti = get_jwt()["jti"]
    from flask import current_app
    expires_delta = current_app.config["JWT_ACCESS_TOKEN_EXPIRES"]
    blacklist_token(jti, expires_delta)
    return success(message="Logged out successfully")


@auth_bp.post("/logout-all")
@jwt_required(refresh=True)
def logout_all():
    """Logout dari semua device — blacklist refresh token."""
    jti = get_jwt()["jti"]
    from flask import current_app
    expires_delta = current_app.config["JWT_REFRESH_TOKEN_EXPIRES"]
    blacklist_token(jti, expires_delta)
    return success(message="Logged out from all devices")


@auth_bp.post("/refresh")
@jwt_required(refresh=True)
def refresh():
    """Gunakan refresh token untuk dapat access token baru."""
    jti = get_jwt()["jti"]
    if is_token_blacklisted(jti):
        return unauthorized("Refresh token has been revoked")

    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    if not user or not user.is_active:
        return unauthorized("User not found or inactive")

    access_token = create_access_token(identity=str(user.id))
    return success(
        {"access_token": access_token, "token_type": "Bearer"},
        "Token refreshed",
    )


@auth_bp.get("/me")
@jwt_required()
def me():
    """Data user yang sedang login."""
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    if not user:
        return error("User not found", 404)
    return success(user.to_dict())
