"""Business errors raised by the service layer.

The API layer maps them to HTTP status codes (see app/api/errors.py), so
services never need to know about HTTP.
"""


class ServiceError(Exception):
    def __init__(self, message: str):
        super().__init__(message)
        self.message = message


class NotFoundError(ServiceError):
    """404 - the thing does not exist (or the caller may not see it)."""


class BusinessRuleError(ServiceError):
    """400 - the request is well-formed but breaks a business rule."""


class ConflictError(ServiceError):
    """409 - clashes with existing data, e.g. a duplicate SKU."""
