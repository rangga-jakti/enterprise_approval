from flask import Blueprint, jsonify
from sqlalchemy import text
from app.core.extensions import db

health_bp = Blueprint("health", __name__)


@health_bp.get("/health")
def health_check():
    """
    Health check endpoint.
    Cek koneksi DB, berguna untuk Docker healthcheck dan load balancer.
    """
    status = {"status": "ok", "services": {}}

    # Cek database
    try:
        db.session.execute(text("SELECT 1"))
        status["services"]["database"] = "ok"
    except Exception as e:
        status["services"]["database"] = f"error: {str(e)}"
        status["status"] = "degraded"

    http_status = 200 if status["status"] == "ok" else 503
    return jsonify(status), http_status


@health_bp.get("/")
def index():
    return jsonify({
        "name": "Enterprise Approval System API",
        "version": "1.0.0",
        "docs": "/health",
    })
