from __future__ import annotations

from typing import Any, Optional


class ApiError(Exception):
    """Represents an error returned by the n8n API or the HTTP client.

    Attributes:
        message: Human-readable message summarizing the error.
        status_code: HTTP status code if available.
        details: Parsed JSON body (if any) for additional context.
        response_text: Raw response text (if any) for debugging.
    """

    def __init__(
        self,
        *,
        message: str,
        status_code: Optional[int],
        details: Optional[Any] = None,
        response_text: Optional[str] = None,
    ) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.details = details
        self.response_text = response_text

    def __str__(self) -> str:  # pragma: no cover - trivial
        base = self.message
        if self.status_code is not None:
            base = f"{base} (status={self.status_code})"
        return base

