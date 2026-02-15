"""Base exception types for the app."""
from typing import Any, Optional


class AppError(Exception):
    """Base application error with optional code and details."""

    def __init__(
        self,
        message: str,
        code: Optional[str] = None,
        details: Optional[Any] = None,
        cause: Optional[BaseException] = None,
    ) -> None:
        super().__init__(message)
        self.message = message
        self.code = code
        self.details = details
        self.cause = cause

    def __str__(self) -> str:
        suffix = f" [code={self.code}]" if self.code else ""
        return f"{self.message}{suffix}"
