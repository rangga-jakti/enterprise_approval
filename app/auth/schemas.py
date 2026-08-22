from marshmallow import Schema, fields, validate, validates, ValidationError
from app.users.model import UserRole


class RegisterSchema(Schema):
    email = fields.Email(required=True, error_messages={"required": "Email is required"})
    password = fields.String(
        required=True,
        validate=validate.Length(min=8, error="Password must be at least 8 characters"),
        load_only=True,
    )
    full_name = fields.String(
        required=True,
        validate=validate.Length(min=2, max=255),
        error_messages={"required": "Full name is required"},
    )
    role = fields.String(
        load_default=UserRole.EMPLOYEE.value,
        validate=validate.OneOf(
            [r.value for r in UserRole],
            error="Invalid role. Must be one of: admin, manager, finance, employee",
        ),
    )
    department = fields.String(validate=validate.Length(max=100), allow_none=True)

    @validates("password")
    def validate_password_strength(self, value):
        if not any(c.isdigit() for c in value):
            raise ValidationError("Password must contain at least one number")
        if not any(c.isalpha() for c in value):
            raise ValidationError("Password must contain at least one letter")


class LoginSchema(Schema):
    email = fields.Email(required=True)
    password = fields.String(required=True, load_only=True)


class TokenResponseSchema(Schema):
    access_token = fields.String()
    refresh_token = fields.String()
    token_type = fields.String()
    user = fields.Dict()
