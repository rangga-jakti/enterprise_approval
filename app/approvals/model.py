from enum import Enum as PyEnum
from app.core.base_model import BaseModel
from app.core.extensions import db


class ApprovalAction(PyEnum):
    APPROVE = "approve"
    REJECT = "reject"


class Approval(BaseModel):
    __tablename__ = "approvals"

    request_id = db.Column(
        db.Integer,
        db.ForeignKey("requests.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    approver_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
    )
    action = db.Column(db.Enum(ApprovalAction), nullable=False)
    stage = db.Column(db.String(50), nullable=False)  # "manager" atau "finance"
    comment = db.Column(db.Text, nullable=True)

    # Relationships
    request = db.relationship("Request", backref="approvals")
    approver = db.relationship("User", foreign_keys=[approver_id])

    def to_dict(self):
        return {
            "id": self.id,
            "request_id": self.request_id,
            "approver_id": self.approver_id,
            "approver": {
                "id": self.approver.id,
                "full_name": self.approver.full_name,
                "role": self.approver.role.value,
            } if self.approver else None,
            "action": self.action.value,
            "stage": self.stage,
            "comment": self.comment,
            "created_at": self.created_at.isoformat(),
        }

    def __repr__(self):
        return f"<Approval request={self.request_id} {self.action.value} by user={self.approver_id}>"
