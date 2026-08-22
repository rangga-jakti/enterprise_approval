import redis
from flask import current_app
from flask_jwt_extended import decode_token
from datetime import timezone

_redis_client = None


def get_redis():
    global _redis_client
    if _redis_client is None:
        _redis_client = redis.from_url(current_app.config["REDIS_URL"])
    return _redis_client


BLACKLIST_PREFIX = "jwt_blacklist:"


def blacklist_token(jti: str, expires_delta):
    """Masukkan JTI token ke Redis blacklist sampai token expired."""
    r = get_redis()
    r.setex(
        f"{BLACKLIST_PREFIX}{jti}",
        int(expires_delta.total_seconds()),
        "revoked",
    )


def is_token_blacklisted(jti: str) -> bool:
    """Cek apakah token sudah di-blacklist."""
    r = get_redis()
    return r.exists(f"{BLACKLIST_PREFIX}{jti}") > 0


def blacklist_token_from_encoded(encoded_token: str):
    """Decode token lalu blacklist — dipakai saat logout."""
    decoded = decode_token(encoded_token)
    jti = decoded["jti"]
    token_type = decoded["type"]

    from flask import current_app
    if token_type == "access":
        expires_delta = current_app.config["JWT_ACCESS_TOKEN_EXPIRES"]
    else:
        expires_delta = current_app.config["JWT_REFRESH_TOKEN_EXPIRES"]

    blacklist_token(jti, expires_delta)
    return jti
