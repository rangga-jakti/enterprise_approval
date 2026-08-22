from flask import jsonify


def success(data=None, message="Success", status_code=200, meta=None):
    """Response sukses standar."""
    response = {
        "success": True,
        "message": message,
    }
    if data is not None:
        response["data"] = data
    if meta is not None:
        response["meta"] = meta
    return jsonify(response), status_code


def created(data=None, message="Created successfully"):
    return success(data=data, message=message, status_code=201)


def error(message="An error occurred", status_code=400, errors=None):
    """Response error standar."""
    response = {
        "success": False,
        "message": message,
    }
    if errors is not None:
        response["errors"] = errors
    return jsonify(response), status_code


def not_found(message="Resource not found"):
    return error(message=message, status_code=404)


def unauthorized(message="Unauthorized"):
    return error(message=message, status_code=401)


def forbidden(message="Forbidden"):
    return error(message=message, status_code=403)


def validation_error(errors, message="Validation failed"):
    return error(message=message, status_code=422, errors=errors)


def paginated(items, total, page, per_page, message="Success"):
    """Response untuk endpoint yang pakai pagination."""
    return success(
        data=items,
        message=message,
        meta={
            "total": total,
            "page": page,
            "per_page": per_page,
            "total_pages": (total + per_page - 1) // per_page,
        },
    )
