from app.core.base_model import BaseModel
from app.core.extensions import db


class AuditLog(BaseModel):
    __tablename__ = "audit_logs"

    # Siapa yang melakukan aksi
    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    # Aksi apa yang dilakukan
    action = db.Column(db.String(100), nullable=False, index=True)
    # Resource apa yang terlibat
    resource_type = db.Column(db.String(50), nullable=False, index=True)  # "request", "user", dll
    resource_id = db.Column(db.Integer, nullable=True)
    # Deskripsi lengkap
    description = db.Column(db.Text, nullable=False)
    # Data tambahan (JSON string)
    extra_data = db.Column(db.Text, nullable=True)
    # IP address
    ip_address = db.Column(db.String(45), nullable=True)

    # Relationship
    user = db.relationship("User", foreign_keys=[user_id])

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "user": {
                "id": self.user.id,
                "full_name": self.user.full_name,
                "email": self.user.email,
            } if self.user else None,
            "action": self.action,
            "resource_type": self.resource_type,
            "resource_id": self.resource_id,
            "description": self.description,
            "ip_address": self.ip_address,
            "created_at": self.created_at.isoformat(),
        }

    def __repr__(self):
        return f"<AuditLog {self.action} on {self.resource_type}#{self.resource_id}>"
