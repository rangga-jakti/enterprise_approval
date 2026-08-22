from functools import wraps
from flask_jwt_extended import verify_jwt_in_request, get_jwt_identity
from app.core.responses import unauthorized, forbidden


def require_role(*roles):
    """
    Decorator untuk proteksi endpoint berdasarkan role.

    Usage:
        @require_role("admin")
        @require_role("admin", "manager")
    """
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            verify_jwt_in_request()

            from app.users.model import User
            user_id = get_jwt_identity()
            user = User.query.get(user_id)

            if not user:
                return unauthorized("User not found")

            if not user.is_active:
                return unauthorized("Account is inactive")

            if user.role.value not in roles:
                return forbidden(
                    f"Access denied. Required role: {', '.join(roles)}"
                )

            return fn(*args, **kwargs)
        return wrapper
    return decorator


def get_current_user():
    """Helper — ambil user object dari JWT identity."""
    from app.users.model import User
    user_id = get_jwt_identity()
    return User.query.get(user_id)
