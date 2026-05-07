class InfrastructureError(Exception):
    """Base infrastructure error."""


class ExternalApiError(InfrastructureError):
    """Raised when external API calls fail."""


class TransientApiError(ExternalApiError):
    """Raised for retryable API failures."""


class RepositoryError(InfrastructureError):
    """Raised for persistence failures."""


class QuotaExceededError(InfrastructureError):
    """Raised when YouTube API quota budget is exhausted."""
