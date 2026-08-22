from marshmallow import Schema, fields, validate
from app.requests.model import RequestCategory


class CreateRequestSchema(Schema):
    title = fields.String(
        required=True,
        validate=validate.Length(min=5, max=255),
        error_messages={"required": "Title is required"},
    )
    description = fields.String(
        required=True,
        validate=validate.Length(min=10),
        error_messages={"required": "Description is required"},
    )
    category = fields.String(
        load_default=RequestCategory.OTHER.value,
        validate=validate.OneOf(
            [c.value for c in RequestCategory],
            error=f"Invalid category. Must be one of: {', '.join([c.value for c in RequestCategory])}",
        ),
    )
    amount = fields.Decimal(
        allow_none=True,
        places=2,
        validate=validate.Range(min=0, error="Amount must be positive"),
    )
    notes = fields.String(allow_none=True, validate=validate.Length(max=1000))


class UpdateRequestSchema(Schema):
    title = fields.String(validate=validate.Length(min=5, max=255))
    description = fields.String(validate=validate.Length(min=10))
    category = fields.String(
        validate=validate.OneOf([c.value for c in RequestCategory])
    )
    amount = fields.Decimal(allow_none=True, places=2, validate=validate.Range(min=0))
    notes = fields.String(allow_none=True, validate=validate.Length(max=1000))
