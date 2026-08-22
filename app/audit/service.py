"""
Audit service — dipanggil dari routes setelah setiap aksi penting.

Contoh penggunaan:
    from app.audit.service import log_action
    log_action(
        user_id=current_user.id,
        action="approve",
        resource_type="request",
        resource_id=req.id,
        description=f"{current_user.full_name} approved Request #{req.id}",
    )
"""

import json
from flask import request as flask_request
from app.core.extensions import db
from app.audit.model import AuditLog


def log_action(
    action: str,
    resource_type: str,
    description: str,
    user_id: int = None,
    resource_id: int = None,
    metadata: dict = None,
):
    """
    Catat satu audit log entry.
    Dipanggil setelah aksi berhasil.
    """
    ip_address = None
    try:
        ip_address = flask_request.remote_addr
    except RuntimeError:
        pass  # Di luar request context (misal: celery task)

    log = AuditLog(
        user_id=user_id,
        action=action,
        resource_type=resource_type,
        resource_id=resource_id,
        description=description,
        extra_data=json.dumps(metadata) if metadata else None,
        ip_address=ip_address,
    )
    db.session.add(log)
    # Tidak commit di sini — biar commit dilakukan bersama operasi utama
    # atau panggil db.session.commit() sendiri kalau perlu


def log_and_commit(
    action: str,
    resource_type: str,
    description: str,
    user_id: int = None,
    resource_id: int = None,
    metadata: dict = None,
):
    """Catat log dan langsung commit — untuk aksi yang tidak punya commit sendiri."""
    log_action(
        action=action,
        resource_type=resource_type,
        description=description,
        user_id=user_id,
        resource_id=resource_id,
        metadata=metadata,
    )
    db.session.commit()
