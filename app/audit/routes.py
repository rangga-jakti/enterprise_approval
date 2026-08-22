from flask import Blueprint, request
from app.core.responses import paginated
from app.core.auth_utils import require_role
from app.audit.model import AuditLog

audit_bp = Blueprint("audit", __name__)


@audit_bp.get("")
@require_role("admin", "manager")
def list_audit_logs():
    """
    List audit logs dengan pagination dan filter.
    Admin & Manager only.
    """
    page = request.args.get("page", 1, type=int)
    per_page = min(request.args.get("per_page", 20, type=int), 100)
    resource_type = request.args.get("resource_type")
    action = request.args.get("action")
    user_id = request.args.get("user_id", type=int)
    resource_id = request.args.get("resource_id", type=int)

    query = AuditLog.query

    if resource_type:
        query = query.filter_by(resource_type=resource_type)
    if action:
        query = query.filter_by(action=action)
    if user_id:
        query = query.filter_by(user_id=user_id)
    if resource_id:
        query = query.filter_by(resource_id=resource_id)

    query = query.order_by(AuditLog.created_at.desc())
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)

    return paginated(
        items=[log.to_dict() for log in pagination.items],
        total=pagination.total,
        page=page,
        per_page=per_page,
    )
