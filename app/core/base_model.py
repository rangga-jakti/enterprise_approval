from datetime import datetime, timezone
from app.core.extensions import db


class TimestampMixin:
    """Tambah created_at dan updated_at ke semua model."""

    created_at = db.Column(
        db.DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    updated_at = db.Column(
        db.DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )


class BaseModel(db.Model, TimestampMixin):
    """Base class untuk semua model. Abstract — tidak punya tabel sendiri."""

    __abstract__ = True

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)

    def save(self):
        """Simpan ke database."""
        db.session.add(self)
        db.session.commit()
        return self

    def delete(self):
        """Hapus dari database."""
        db.session.delete(self)
        db.session.commit()

    def to_dict(self):
        """Override di masing-masing model untuk serialisasi."""
        raise NotImplementedError

    @classmethod
    def get_by_id(cls, id):
        return cls.query.get(id)

    @classmethod
    def get_all(cls):
        return cls.query.all()
