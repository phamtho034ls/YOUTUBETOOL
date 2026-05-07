class DomainError(Exception):
    """Base domain exception."""


class ScoringRuleError(DomainError):
    """Raised when scoring invariants are broken."""
