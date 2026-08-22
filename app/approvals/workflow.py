"""
Workflow engine untuk approval system.

Flow:
  SUBMITTED → (Manager approve) → MANAGER_REVIEW
  MANAGER_REVIEW → (Finance approve) → FINANCE_REVIEW  
  FINANCE_REVIEW → (Finance approve) → APPROVED
  
  Setiap stage bisa di-reject → REJECTED

Stage mapping:
  submitted     → harus di-approve oleh manager → jadi manager_review
  manager_review → harus di-approve oleh finance → jadi finance_review
  finance_review → harus di-approve oleh finance → jadi approved
"""

from app.requests.model import RequestStatus
from app.users.model import UserRole


# Mendefinisikan siapa yang boleh approve di setiap stage
STAGE_CONFIG = {
    RequestStatus.SUBMITTED: {
        "stage_name": "manager",
        "allowed_roles": [UserRole.MANAGER, UserRole.ADMIN],
        "next_status": RequestStatus.MANAGER_REVIEW,
    },
    RequestStatus.MANAGER_REVIEW: {
        "stage_name": "finance",
        "allowed_roles": [UserRole.FINANCE, UserRole.ADMIN],
        "next_status": RequestStatus.FINANCE_REVIEW,
    },
    RequestStatus.FINANCE_REVIEW: {
        "stage_name": "finance",
        "allowed_roles": [UserRole.FINANCE, UserRole.ADMIN],
        "next_status": RequestStatus.APPROVED,
    },
}

# Status yang bisa di-approve
APPROVABLE_STATUSES = list(STAGE_CONFIG.keys())

# Status yang bisa di-reject
REJECTABLE_STATUSES = [
    RequestStatus.SUBMITTED,
    RequestStatus.MANAGER_REVIEW,
    RequestStatus.FINANCE_REVIEW,
]


def get_stage_config(status):
    """Dapatkan config untuk status saat ini."""
    return STAGE_CONFIG.get(status)


def can_approve(user, request):
    """
    Cek apakah user boleh approve request ini.
    Returns (bool, str) — (boleh, alasan jika tidak boleh)
    """
    config = get_stage_config(request.status)

    if not config:
        return False, f"Request cannot be approved in '{request.status.value}' status"

    if user.role not in config["allowed_roles"]:
        allowed = [r.value for r in config["allowed_roles"]]
        return False, f"Only {', '.join(allowed)} can approve at this stage"

    # Pastikan approver bukan requester sendiri
    if user.id == request.requester_id:
        return False, "You cannot approve your own request"

    return True, None


def can_reject(user, request):
    """
    Cek apakah user boleh reject request ini.
    Returns (bool, str)
    """
    if request.status not in REJECTABLE_STATUSES:
        return False, f"Request cannot be rejected in '{request.status.value}' status"

    config = get_stage_config(request.status)
    if not config:
        return False, "Invalid request status for rejection"

    if user.role not in config["allowed_roles"]:
        allowed = [r.value for r in config["allowed_roles"]]
        return False, f"Only {', '.join(allowed)} can reject at this stage"

    if user.id == request.requester_id:
        return False, "You cannot reject your own request"

    return True, None


def get_next_status(current_status):
    """Dapatkan status berikutnya setelah approve."""
    config = STAGE_CONFIG.get(current_status)
    return config["next_status"] if config else None


def get_stage_name(current_status):
    """Dapatkan nama stage saat ini."""
    config = STAGE_CONFIG.get(current_status)
    return config["stage_name"] if config else "unknown"
