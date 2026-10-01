class DomainException(Exception):
    """Base exception for all domain-level exceptions."""
    pass

class EntityNotFoundException(DomainException):
    """Raised when a requested domain entity is not found."""
    pass

class BusinessRuleViolationException(DomainException):
    """Raised when a operation violates a core domain business rule."""
    pass

class UserAlreadyExistsException(DomainException):
    """Raised when registering an email that already has an account."""
    pass

class InvalidCredentialsException(DomainException):
    """Raised when login credentials don't match an existing account."""
    pass

class ExternalServiceException(DomainException):
    """Raised when a dependent external/infrastructure service (transcription,
    document parsing, an AI provider) fails or is unreachable."""
    pass
