from enum import Enum as PyEnum
from app.core.base_model import BaseModel
from app.core.extensions import db


class RequestStatus(PyEnum):
    DRAFT = "draft"
    SUBMITTED = "submitted"
    MANAGER_REVIEW = "manager_review"
    FINANCE_REVIEW = "finance_review"
    APPROVED = "approved"
    REJECTED = "rejected"
    CANCELLED = "cancelled"


class RequestCategory(PyEnum):
    PROCUREMENT = "procurement"       # pembelian barang/jasa
    TRAVEL = "travel"                 # perjalanan dinas
    REIMBURSEMENT = "reimbursement"   # penggantian biaya
    BUDGET = "budget"                 # pengajuan anggaran
    OTHER = "other"


class Request(BaseModel):
    __tablename__ = "requests"

    title = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text, nullable=False)
    category = db.Column(
        db.Enum(RequestCategory),
        nullable=False,
        default=RequestCategory.OTHER,
    )
    amount = db.Column(db.Numeric(15, 2), nullable=True)  # estimasi biaya
    status = db.Column(
        db.Enum(RequestStatus),
        nullable=False,
        default=RequestStatus.DRAFT,
        index=True,
    )
    notes = db.Column(db.Text, nullable=True)  # catatan tambahan dari requester

    # Foreign keys
    requester_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )

    # Relationships
    requester = db.relationship("User", foreign_keys=[requester_id], backref="requests")

    # Tracking kapan status berubah
    submitted_at = db.Column(db.DateTime(timezone=True), nullable=True)
    approved_at = db.Column(db.DateTime(timezone=True), nullable=True)
    rejected_at = db.Column(db.DateTime(timezone=True), nullable=True)
    cancelled_at = db.Column(db.DateTime(timezone=True), nullable=True)

    @property
    def is_editable(self):
        """Hanya bisa diedit saat masih draft."""
        return self.status == RequestStatus.DRAFT

    @property
    def is_cancellable(self):
        """Bisa di-cancel selama belum approved/rejected/cancelled."""
        return self.status not in (
            RequestStatus.APPROVED,
            RequestStatus.REJECTED,
            RequestStatus.CANCELLED,
        )

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "category": self.category.value,
            "amount": float(self.amount) if self.amount else None,
            "status": self.status.value,
            "notes": self.notes,
            "requester_id": self.requester_id,
            "requester": {
                "id": self.requester.id,
                "full_name": self.requester.full_name,
                "email": self.requester.email,
                "department": self.requester.department,
            } if self.requester else None,
            "submitted_at": self.submitted_at.isoformat() if self.submitted_at else None,
            "approved_at": self.approved_at.isoformat() if self.approved_at else None,
            "rejected_at": self.rejected_at.isoformat() if self.rejected_at else None,
            "cancelled_at": self.cancelled_at.isoformat() if self.cancelled_at else None,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }

    def __repr__(self):
        return f"<Request #{self.id} '{self.title}' [{self.status.value}]>"
