"""Shared exception types and FastAPI exception handlers."""
from fastapi import Request
from fastapi.responses import JSONResponse


class RAGServiceError(Exception):
    """Base exception for all RAG platform services."""

    def __init__(self, message: str, status_code: int = 500, details: dict | None = None):
        self.message = message
        self.status_code = status_code
        self.details = details or {}
        super().__init__(message)


class NotFoundError(RAGServiceError):
    def __init__(self, message: str = "Resource not found", details: dict | None = None):
        super().__init__(message, status_code=404, details=details)


class ValidationError(RAGServiceError):
    def __init__(self, message: str = "Invalid request", details: dict | None = None):
        super().__init__(message, status_code=422, details=details)


class UnauthorizedError(RAGServiceError):
    def __init__(self, message: str = "Unauthorized", details: dict | None = None):
        super().__init__(message, status_code=401, details=details)


class UpstreamServiceError(RAGServiceError):
    def __init__(self, message: str = "Upstream service failure", details: dict | None = None):
        super().__init__(message, status_code=502, details=details)


async def rag_exception_handler(request: Request, exc: RAGServiceError) -> JSONResponse:
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": exc.message, "details": exc.details},
    )


def register_exception_handlers(app):
    app.add_exception_handler(RAGServiceError, rag_exception_handler)
