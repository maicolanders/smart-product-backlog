from fastapi import HTTPException, status

from src.domain.exceptions import (
    BusinessRuleViolationException,
    EntityNotFoundException,
    ExternalServiceException,
)

HANDLED_EXCEPTIONS = (
    EntityNotFoundException,
    BusinessRuleViolationException,
    ExternalServiceException,
)


def to_http_exception(exc: Exception) -> HTTPException:
    if isinstance(exc, EntityNotFoundException):
        return HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc))
    if isinstance(exc, ExternalServiceException):
        return HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(exc))
    return HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc))
