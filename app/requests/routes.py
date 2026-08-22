from datetime import datetime, timezone
from flask import Blueprint, request
from flask_jwt_extended import jwt_required
from marshmallow import ValidationError

from app.core.responses import success, created, error, not_found, forbidden, validation_error, paginated
from app.core.auth_utils import get_current_user
from app.core.extensions import db
from app.requests.model import Request, RequestStatus, RequestCategory
from app.requests.schemas import CreateRequestSchema, UpdateRequestSchema
from app.users.model import UserRole

requests_bp = Blueprint("requests", __name__)

create_schema = CreateRequestSchema()
update_schema = UpdateRequestSchema()


@requests_bp.post("")
@jwt_required()
def create_request():
    try:
        data = create_schema.load(request.get_json() or {})
    except ValidationError as e:
        return validation_error(e.messages)

    current_user = get_current_user()

    req = Request(
        title=data["title"],
        description=data["description"],
        category=RequestCategory(data.get("category", RequestCategory.OTHER.value)),
        amount=data.get("amount"),
        notes=data.get("notes"),
        requester_id=current_user.id,
        status=RequestStatus.DRAFT,
    )
    db.session.add(req)

    from app.audit.service import log_action
    db.session.flush()  # Supaya req.id ter-generate sebelum log
    log_action(
        user_id=current_user.id,
        action="create",
        resource_type="request",
        resource_id=req.id,
        description=f"{current_user.full_name} created Request #{req.id}: '{req.title}'",
    )
    db.session.commit()

    return created(req.to_dict(), "Request created successfully")


@requests_bp.get("")
@jwt_required()
def list_requests():
    current_user = get_current_user()
    page = request.args.get("page", 1, type=int)
    per_page = min(request.args.get("per_page", 20, type=int), 100)
    status_filter = request.args.get("status")
    category_filter = request.args.get("category")

    query = Request.query

    if current_user.role == UserRole.EMPLOYEE:
        query = query.filter_by(requester_id=current_user.id)

    if status_filter:
        try:
            query = query.filter_by(status=RequestStatus(status_filter))
        except ValueError:
            return error(f"Invalid status: {status_filter}", 400)

    if category_filter:
        try:
            query = query.filter_by(category=RequestCategory(category_filter))
        except ValueError:
            return error(f"Invalid category: {category_filter}", 400)

    query = query.order_by(Request.created_at.desc())
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)

    return paginated(
        items=[r.to_dict() for r in pagination.items],
        total=pagination.total,
        page=page,
        per_page=per_page,
    )


@requests_bp.get("/<int:request_id>")
@jwt_required()
def get_request(request_id):
    current_user = get_current_user()
    req = Request.query.get(request_id)

    if not req:
        return not_found("Request not found")

    if current_user.role == UserRole.EMPLOYEE and req.requester_id != current_user.id:
        return forbidden("You can only view your own requests")

    return success(req.to_dict())


@requests_bp.put("/<int:request_id>")
@jwt_required()
def update_request(request_id):
    try:
        data = update_schema.load(request.get_json() or {})
    except ValidationError as e:
        return validation_error(e.messages)

    if not data:
        return error("No data provided", 400)

    current_user = get_current_user()
    req = Request.query.get(request_id)

    if not req:
        return not_found("Request not found")

    if req.requester_id != current_user.id:
        return forbidden("You can only edit your own requests")

    if not req.is_editable:
        return error(f"Request cannot be edited in '{req.status.value}' status.", 400)

    if "title" in data:
        req.title = data["title"]
    if "description" in data:
        req.description = data["description"]
    if "category" in data:
        req.category = RequestCategory(data["category"])
    if "amount" in data:
        req.amount = data["amount"]
    if "notes" in data:
        req.notes = data["notes"]

    from app.audit.service import log_action
    log_action(
        user_id=current_user.id,
        action="update",
        resource_type="request",
        resource_id=req.id,
        description=f"{current_user.full_name} updated Request #{req.id}",
    )
    db.session.commit()
    return success(req.to_dict(), "Request updated successfully")


@requests_bp.post("/<int:request_id>/submit")
@jwt_required()
def submit_request(request_id):
    current_user = get_current_user()
    req = Request.query.get(request_id)

    if not req:
        return not_found("Request not found")

    if req.requester_id != current_user.id:
        return forbidden("You can only submit your own requests")

    if req.status != RequestStatus.DRAFT:
        return error(f"Only DRAFT requests can be submitted. Current: '{req.status.value}'", 400)

    req.status = RequestStatus.SUBMITTED
    req.submitted_at = datetime.now(timezone.utc)

    from app.audit.service import log_action
    log_action(
        user_id=current_user.id,
        action="submit",
        resource_type="request",
        resource_id=req.id,
        description=f"{current_user.full_name} submitted Request #{req.id}: '{req.title}'",
    )
    db.session.commit()

    return success(req.to_dict(), "Request submitted successfully")


@requests_bp.delete("/<int:request_id>")
@jwt_required()
def cancel_request(request_id):
    current_user = get_current_user()
    req = Request.query.get(request_id)

    if not req:
        return not_found("Request not found")

    if current_user.role != UserRole.ADMIN and req.requester_id != current_user.id:
        return forbidden("You can only cancel your own requests")

    if not req.is_cancellable:
        return error(f"Request cannot be cancelled in '{req.status.value}' status.", 400)

    req.status = RequestStatus.CANCELLED
    req.cancelled_at = datetime.now(timezone.utc)

    from app.audit.service import log_action
    log_action(
        user_id=current_user.id,
        action="cancel",
        resource_type="request",
        resource_id=req.id,
        description=f"{current_user.full_name} cancelled Request #{req.id}",
    )
    db.session.commit()

    return success(req.to_dict(), "Request cancelled successfully")
