class DomainException(Exception):
    """Base exception for all domain-level exceptions."""
    pass

class EntityNotFoundException(DomainException):
    """Raised when a requested domain entity is not found."""
    pass

class BusinessRuleViolationException(DomainException):
    """Raised when a operation violates a core domain business rule."""
    pass
