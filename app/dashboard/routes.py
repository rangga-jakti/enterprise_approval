from flask import Blueprint, request
from flask_jwt_extended import jwt_required
from sqlalchemy import func

from app.core.responses import success
from app.core.auth_utils import get_current_user
from app.core.extensions import db
from app.requests.model import Request, RequestStatus, RequestCategory
from app.users.model import User, UserRole

dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.get("")
@jwt_required()
def get_dashboard():
    """
    Dashboard statistik.
    - Employee: hanya lihat statistik milik sendiri
    - Manager/Finance/Admin: lihat semua + breakdown per kategori dan per user
    """
    current_user = get_current_user()

    if current_user.role == UserRole.EMPLOYEE:
        return _employee_dashboard(current_user)
    else:
        return _admin_dashboard(current_user)


def _employee_dashboard(user):
    """Dashboard untuk employee — statistik request milik sendiri."""
    base = Request.query.filter_by(requester_id=user.id)

    stats = {
        "total": base.count(),
        "by_status": {},
        "recent_requests": [],
    }

    for status in RequestStatus:
        count = base.filter_by(status=status).count()
        if count > 0:
            stats["by_status"][status.value] = count

    recent = base.order_by(Request.created_at.desc()).limit(5).all()
    stats["recent_requests"] = [
        {
            "id": r.id,
            "title": r.title,
            "status": r.status.value,
            "amount": float(r.amount) if r.amount else None,
            "created_at": r.created_at.isoformat(),
        }
        for r in recent
    ]

    return success(stats)


def _admin_dashboard(user):
    """Dashboard untuk manager/finance/admin — statistik global."""

    # Total per status
    status_counts = db.session.query(
        Request.status, func.count(Request.id)
    ).group_by(Request.status).all()

    by_status = {s.value: 0 for s in RequestStatus}
    for status, count in status_counts:
        by_status[status.value] = count

    # Total per kategori
    category_counts = db.session.query(
        Request.category, func.count(Request.id)
    ).group_by(Request.category).all()

    by_category = {c.value: 0 for c in RequestCategory}
    for category, count in category_counts:
        by_category[category.value] = count

    # Total request dan user
    total_requests = Request.query.count()
    total_users = User.query.count()
    from app.users.model import UserStatus
    total_active_users = User.query.filter_by(status=UserStatus.ACTIVE).count()

    # Pending approval (butuh tindakan)
    pending_count = Request.query.filter(
        Request.status.in_([
            RequestStatus.SUBMITTED,
            RequestStatus.MANAGER_REVIEW,
            RequestStatus.FINANCE_REVIEW,
        ])
    ).count()

    # Request terbaru (10 terakhir)
    recent = Request.query.order_by(Request.created_at.desc()).limit(10).all()
    recent_requests = [
        {
            "id": r.id,
            "title": r.title,
            "status": r.status.value,
            "requester": r.requester.full_name if r.requester else None,
            "amount": float(r.amount) if r.amount else None,
            "created_at": r.created_at.isoformat(),
        }
        for r in recent
    ]

    # Top requesters (siapa yang paling banyak bikin request)
    top_requesters = db.session.query(
        User.full_name,
        User.department,
        func.count(Request.id).label("total"),
    ).join(Request, Request.requester_id == User.id)\
     .group_by(User.id, User.full_name, User.department)\
     .order_by(func.count(Request.id).desc())\
     .limit(5).all()

    stats = {
        "summary": {
            "total_requests": total_requests,
            "pending_approval": pending_count,
            "approved": by_status.get("approved", 0),
            "rejected": by_status.get("rejected", 0),
            "total_users": total_users,
            "active_users": total_active_users,
        },
        "by_status": by_status,
        "by_category": by_category,
        "recent_requests": recent_requests,
        "top_requesters": [
            {
                "full_name": name,
                "department": dept,
                "total_requests": total,
            }
            for name, dept, total in top_requesters
        ],
    }

    return success(stats)
