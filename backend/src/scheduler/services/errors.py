"""Domain/service errors.

Framework-agnostic: services raise these, and the API layer (main.py) maps them to
HTTP status codes. The service never imports FastAPI.
"""


class ServiceError(Exception):
    """Base class for service-layer errors."""


class NotFoundError(ServiceError):
    """A requested entity does not exist (maps to HTTP 404)."""


class BusinessRuleError(ServiceError):
    """Input violates a business rule (maps to HTTP 400)."""


class ConflictError(ServiceError):
    """Input conflicts with existing data, e.g. a uniqueness clash (maps to HTTP 409)."""
