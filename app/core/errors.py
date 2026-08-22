from flask import jsonify
from app.core.responses import error, not_found, unauthorized, forbidden


def register_error_handlers(app):
    """Daftarkan semua error handler ke Flask app."""

    @app.errorhandler(400)
    def bad_request(e):
        return error("Bad request", 400)

    @app.errorhandler(401)
    def unauthorized_handler(e):
        return unauthorized("Authentication required")

    @app.errorhandler(403)
    def forbidden_handler(e):
        return forbidden("You don't have permission to access this resource")

    @app.errorhandler(404)
    def not_found_handler(e):
        return not_found("The requested resource was not found")

    @app.errorhandler(405)
    def method_not_allowed(e):
        return error("Method not allowed", 405)

    @app.errorhandler(422)
    def unprocessable_entity(e):
        return error("Unprocessable entity", 422)

    @app.errorhandler(429)
    def rate_limit_exceeded(e):
        return error("Too many requests. Please slow down.", 429)

    @app.errorhandler(500)
    def internal_server_error(e):
        return error("Internal server error", 500)
