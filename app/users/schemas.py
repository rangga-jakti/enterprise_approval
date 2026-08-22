from marshmallow import Schema, fields, validate
from app.users.model import UserRole, UserStatus


class UserSchema(Schema):
    id = fields.Int(dump_only=True)
    email = fields.Email(dump_only=True)
    full_name = fields.String(dump_only=True)
    role = fields.String(dump_only=True)
    status = fields.String(dump_only=True)
    department = fields.String(dump_only=True, allow_none=True)
    created_at = fields.DateTime(dump_only=True)


class UpdateRoleSchema(Schema):
    role = fields.String(
        required=True,
        validate=validate.OneOf(
            [r.value for r in UserRole],
            error=f"Invalid role. Must be one of: {', '.join([r.value for r in UserRole])}",
        ),
    )


class UpdateStatusSchema(Schema):
    status = fields.String(
        required=True,
        validate=validate.OneOf(
            [s.value for s in UserStatus],
            error=f"Invalid status. Must be one of: {', '.join([s.value for s in UserStatus])}",
        ),
    )


class UpdateProfileSchema(Schema):
    full_name = fields.String(validate=validate.Length(min=2, max=255))
    department = fields.String(validate=validate.Length(max=100), allow_none=True)
