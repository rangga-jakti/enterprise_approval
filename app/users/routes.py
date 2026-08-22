from flask import Blueprint, request
from flask_jwt_extended import jwt_required
from marshmallow import ValidationError

from app.core.responses import success, error, not_found, forbidden, validation_error, paginated
from app.core.auth_utils import require_role, get_current_user
from app.core.extensions import db
from app.users.model import User, UserRole, UserStatus
from app.users.schemas import UpdateRoleSchema, UpdateStatusSchema, UpdateProfileSchema

users_bp = Blueprint("users", __name__)

update_role_schema = UpdateRoleSchema()
update_status_schema = UpdateStatusSchema()
update_profile_schema = UpdateProfileSchema()


@users_bp.get("")
@require_role("admin", "manager")
def list_users():
    """
    List semua user dengan pagination dan filter.
    Admin & Manager bisa akses.
    """
    page = request.args.get("page", 1, type=int)
    per_page = min(request.args.get("per_page", 20, type=int), 100)
    role_filter = request.args.get("role")
    status_filter = request.args.get("status", "active")

    query = User.query

    if role_filter:
        try:
            query = query.filter_by(role=UserRole(role_filter))
        except ValueError:
            return error(f"Invalid role filter: {role_filter}", 400)

    if status_filter:
        try:
            query = query.filter_by(status=UserStatus(status_filter))
        except ValueError:
            return error(f"Invalid status filter: {status_filter}", 400)

    query = query.order_by(User.created_at.desc())
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)

    return paginated(
        items=[u.to_dict() for u in pagination.items],
        total=pagination.total,
        page=page,
        per_page=per_page,
    )


@users_bp.get("/<int:user_id>")
@jwt_required()
def get_user(user_id):
    """
    Detail user.
    User bisa lihat profil sendiri, admin/manager bisa lihat semua.
    """
    current_user = get_current_user()
    if not current_user:
        return error("User not found", 404)

    # Employee hanya bisa lihat profil sendiri
    if current_user.role == UserRole.EMPLOYEE and current_user.id != user_id:
        return forbidden("You can only view your own profile")

    user = User.query.get(user_id)
    if not user:
        return not_found("User not found")

    return success(user.to_dict())


@users_bp.put("/<int:user_id>/role")
@require_role("admin")
def update_role(user_id):
    """Ganti role user. Admin only."""
    try:
        data = update_role_schema.load(request.get_json() or {})
    except ValidationError as e:
        return validation_error(e.messages)

    user = User.query.get(user_id)
    if not user:
        return not_found("User not found")

    current_user = get_current_user()
    if user.id == current_user.id:
        return error("Cannot change your own role", 400)

    old_role = user.role.value
    user.role = UserRole(data["role"])
    db.session.commit()

    return success(
        user.to_dict(),
        f"Role updated from {old_role} to {user.role.value}",
    )


@users_bp.put("/<int:user_id>/status")
@require_role("admin")
def update_status(user_id):
    """Activate/deactivate user. Admin only."""
    try:
        data = update_status_schema.load(request.get_json() or {})
    except ValidationError as e:
        return validation_error(e.messages)

    user = User.query.get(user_id)
    if not user:
        return not_found("User not found")

    current_user = get_current_user()
    if user.id == current_user.id:
        return error("Cannot change your own status", 400)

    user.status = UserStatus(data["status"])
    db.session.commit()

    return success(user.to_dict(), f"User status updated to {user.status.value}")


@users_bp.put("/me")
@jwt_required()
def update_profile():
    """Update profil sendiri — semua role bisa."""
    try:
        data = update_profile_schema.load(request.get_json() or {})
    except ValidationError as e:
        return validation_error(e.messages)

    if not data:
        return error("No data provided", 400)

    current_user = get_current_user()
    if not current_user:
        return not_found("User not found")

    if "full_name" in data:
        current_user.full_name = data["full_name"]
    if "department" in data:
        current_user.department = data["department"]

    db.session.commit()
    return success(current_user.to_dict(), "Profile updated")


@users_bp.get("/me")
@jwt_required()
def my_profile():
    """Profil user yang sedang login."""
    current_user = get_current_user()
    if not current_user:
        return not_found("User not found")
    return success(current_user.to_dict())
