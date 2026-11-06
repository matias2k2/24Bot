"""Custom exceptions for the login bot."""
from __future__ import annotations


class LoginBotError(Exception):
    """Base exception for all login bot errors."""


class PageLoadError(LoginBotError):
    """Raised when the login page fails to load within the timeout."""


class LoginFailedError(LoginBotError):
    """Raised when the server rejects the credentials (explicit error message)."""
