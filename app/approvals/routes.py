from datetime import datetime, timezone
from flask import Blueprint, request
from flask_jwt_extended import jwt_required
from marshmallow import Schema, fields, ValidationError

from app.core.responses import success, error, not_found, forbidden, validation_error
from app.core.auth_utils import get_current_user
from app.core.extensions import db
from app.requests.model import Request, RequestStatus
from app.approvals.model import Approval, ApprovalAction
from app.approvals.workflow import can_approve, can_reject, get_next_status, get_stage_name

approvals_bp = Blueprint("approvals", __name__)


class ApprovalActionSchema(Schema):
    comment = fields.String(allow_none=True, load_default=None)


action_schema = ApprovalActionSchema()


@approvals_bp.post("/<int:request_id>/approve")
@jwt_required()
def approve_request(request_id):
    try:
        data = action_schema.load(request.get_json() or {})
    except ValidationError as e:
        return validation_error(e.messages)

    current_user = get_current_user()
    req = Request.query.get(request_id)

    if not req:
        return not_found("Request not found")

    allowed, reason = can_approve(current_user, req)
    if not allowed:
        return forbidden(reason)

    stage_name = get_stage_name(req.status)
    approval = Approval(
        request_id=req.id,
        approver_id=current_user.id,
        action=ApprovalAction.APPROVE,
        stage=stage_name,
        comment=data.get("comment"),
    )
    db.session.add(approval)

    next_status = get_next_status(req.status)
    req.status = next_status

    if next_status == RequestStatus.APPROVED:
        req.approved_at = datetime.now(timezone.utc)

    from app.audit.service import log_action
    log_action(
        user_id=current_user.id,
        action="approve",
        resource_type="request",
        resource_id=req.id,
        description=f"{current_user.full_name} approved Request #{req.id} at {stage_name} stage → {next_status.value}",
    )
    db.session.commit()

    return success(
        {"request": req.to_dict(), "approval": approval.to_dict()},
        f"Request approved. Status: {next_status.value}",
    )


@approvals_bp.post("/<int:request_id>/reject")
@jwt_required()
def reject_request(request_id):
    try:
        data = action_schema.load(request.get_json() or {})
    except ValidationError as e:
        return validation_error(e.messages)

    current_user = get_current_user()
    req = Request.query.get(request_id)

    if not req:
        return not_found("Request not found")

    allowed, reason = can_reject(current_user, req)
    if not allowed:
        return forbidden(reason)

    stage_name = get_stage_name(req.status)
    approval = Approval(
        request_id=req.id,
        approver_id=current_user.id,
        action=ApprovalAction.REJECT,
        stage=stage_name,
        comment=data.get("comment"),
    )
    db.session.add(approval)

    req.status = RequestStatus.REJECTED
    req.rejected_at = datetime.now(timezone.utc)

    from app.audit.service import log_action
    log_action(
        user_id=current_user.id,
        action="reject",
        resource_type="request",
        resource_id=req.id,
        description=f"{current_user.full_name} rejected Request #{req.id} at {stage_name} stage",
    )
    db.session.commit()

    return success(
        {"request": req.to_dict(), "approval": approval.to_dict()},
        "Request rejected",
    )


@approvals_bp.get("/<int:request_id>/approvals")
@jwt_required()
def get_approval_history(request_id):
    current_user = get_current_user()
    req = Request.query.get(request_id)

    if not req:
        return not_found("Request not found")

    from app.users.model import UserRole
    if current_user.role == UserRole.EMPLOYEE and req.requester_id != current_user.id:
        return forbidden("You can only view approvals for your own requests")

    approvals = Approval.query.filter_by(request_id=request_id)\
        .order_by(Approval.created_at.asc()).all()

    return success([a.to_dict() for a in approvals])
