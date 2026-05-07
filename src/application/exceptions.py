class ApplicationError(Exception):
    """Base application layer exception."""


class UseCaseInputError(ApplicationError):
    """Raised when request DTO validation fails."""


class UseCaseExecutionError(ApplicationError):
    """Raised when a use case fails during execution."""
