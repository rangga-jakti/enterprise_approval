from enum import Enum as PyEnum
from passlib.hash import bcrypt
from app.core.base_model import BaseModel
from app.core.extensions import db


class UserRole(PyEnum):
    ADMIN = "admin"
    MANAGER = "manager"
    FINANCE = "finance"
    EMPLOYEE = "employee"


class UserStatus(PyEnum):
    ACTIVE = "active"
    INACTIVE = "inactive"


class User(BaseModel):
    __tablename__ = "users"

    email = db.Column(db.String(255), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    full_name = db.Column(db.String(255), nullable=False)
    role = db.Column(
        db.Enum(UserRole),
        nullable=False,
        default=UserRole.EMPLOYEE,
    )
    status = db.Column(
        db.Enum(UserStatus),
        nullable=False,
        default=UserStatus.ACTIVE,
    )
    department = db.Column(db.String(100), nullable=True)

    def set_password(self, password: str):
        self.password_hash = bcrypt.hash(password)

    def check_password(self, password: str) -> bool:
        return bcrypt.verify(password, self.password_hash)

    @property
    def is_active(self) -> bool:
        return self.status == UserStatus.ACTIVE

    def to_dict(self):
        return {
            "id": self.id,
            "email": self.email,
            "full_name": self.full_name,
            "role": self.role.value,
            "status": self.status.value,
            "department": self.department,
            "created_at": self.created_at.isoformat(),
        }

    def __repr__(self):
        return f"<User {self.email} ({self.role.value})>"
