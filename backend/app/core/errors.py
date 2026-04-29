from fastapi import Request, HTTPException
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from slowapi.errors import RateLimitExceeded
from typing import Union
import logging
from app.core.config import settings

logger = logging.getLogger(__name__)


class BusinessError(Exception):
    def __init__(self, message: str, status_code: int = 400):
        self.message = message
        self.status_code = status_code
        super().__init__(message)


class NotFoundError(BusinessError):
    def __init__(self, resource: str = "Resource"):
        super().__init__(f"{resource} not found", 404)


class InsufficientStockError(BusinessError):
    def __init__(self, product_id: int, requested: int, available: int):
        message = f"Insufficient stock for product {product_id}: requested {requested}, available {available}"
        super().__init__(message, 400)


def create_problem_response(
    status_code: int,
    type: str,
    title: str,
    detail: str,
    instance: str,
) -> JSONResponse:
    content = {
        "type": type,
        "title": title,
        "status": status_code,
        "detail": detail,
        "instance": instance,
    }
    return JSONResponse(
        status_code=status_code,
        content=content,
        media_type="application/problem+json",
    )


async def http_exception_handler(request: Request, exc: HTTPException):
    return create_problem_response(
        status_code=exc.status_code,
        type=f"/errors/{exc.__class__.__name__.lower().replace('exception', '')}",
        title=exc.__class__.__name__,
        detail=exc.detail,
        instance=request.url.path,
    )


async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return create_problem_response(
        status_code=422,
        type="/errors/validation-error",
        title="Validation Error",
        detail=str(exc.errors()),
        instance=request.url.path,
    )


async def unhandled_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return create_problem_response(
        status_code=500,
        type="/errors/internal-server-error",
        title="Internal Server Error",
        detail="An unexpected error occurred" if settings.ENVIRONMENT == "production" else str(exc),
        instance=request.url.path,
    )


async def rate_limit_exceeded_handler(request: Request, exc: RateLimitExceeded):
    response = create_problem_response(
        status_code=429,
        type="/errors/rate-limit",
        title="Too Many Requests",
        detail="Rate limit exceeded. Please try again later.",
        instance=request.url.path,
    )
    response.headers["Retry-After"] = str(exc.retry_after)
    return response


def add_exception_handlers(app):
    from app.core.config import settings
    app.add_exception_handler(HTTPException, http_exception_handler)
    app.add_exception_handler(RequestValidationError, validation_exception_handler)
    app.add_exception_handler(Exception, unhandled_exception_handler)
    app.add_exception_handler(RateLimitExceeded, rate_limit_exceeded_handler)
