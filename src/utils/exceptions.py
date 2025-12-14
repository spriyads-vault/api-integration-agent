"""
Custom Exception Hierarchy

This module defines custom exceptions for the API Integration Agent.
Having specific exception types allows for targeted error handling
and provides better context about what went wrong.

Exception Hierarchy:
    AgentException (base)
    ├── ValidationError
    │   ├── InvalidInputError
    │   ├── MissingRequiredFieldError
    │   └── FormatError
    ├── ToolError
    │   ├── PatternMatcherError
    │   ├── DocFetcherError
    │   └── CodeGeneratorError
    ├── APIError
    │   ├── AuthenticationError
    │   ├── RateLimitError
    │   └── ServiceUnavailableError
    ├── NetworkError
    │   ├── TimeoutError
    │   └── ConnectionError
    └── AgentRuntimeError
        ├── MaxIterationsError
        └── ContextError

Usage:
    from src.utils.exceptions import ValidationError, InvalidInputError

    def validate_phone(phone):
        if not phone.startswith('+'):
            raise InvalidInputError(
                "Phone number must start with '+'",
                field='phone',
                value=phone
            )
"""

from typing import Optional, Dict, Any


# ============================================================================
# Base Exception
# ============================================================================

class AgentException(Exception):
    """
    Base exception for all agent-related errors.

    All custom exceptions inherit from this, allowing us to catch
    any agent-specific error with a single except block.

    Attributes:
        message: Human-readable error message
        error_code: Machine-readable error code
        details: Additional context about the error
        suggestion: Suggested fix for the user
    """

    def __init__(
        self,
        message: str,
        error_code: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None,
        suggestion: Optional[str] = None
    ):
        """
        Initialize the exception.

        Args:
            message: Human-readable error message
            error_code: Machine-readable error code (e.g., 'VALIDATION_ERROR')
            details: Additional context (field names, values, etc.)
            suggestion: Suggested fix for the user
        """
        super().__init__(message)
        self.message = message
        self.error_code = error_code or self.__class__.__name__.upper()
        self.details = details or {}
        self.suggestion = suggestion

    def to_dict(self) -> Dict[str, Any]:
        """
        Convert exception to dictionary format.

        Returns:
            Dictionary with error information

        This is useful for API responses and logging.
        """
        result = {
            'success': False,
            'error': self.message,
            'error_code': self.error_code,
            'details': self.details
        }

        if self.suggestion:
            result['suggestion'] = self.suggestion

        return result

    def __str__(self) -> str:
        """String representation of the error."""
        if self.suggestion:
            return f"{self.message} (Suggestion: {self.suggestion})"
        return self.message


# ============================================================================
# Validation Errors
# ============================================================================

class ValidationError(AgentException):
    """
    Base class for input validation errors.

    Raised when user input doesn't meet requirements.
    """

    def __init__(
        self,
        message: str,
        field: Optional[str] = None,
        value: Optional[Any] = None,
        suggestion: Optional[str] = None
    ):
        """
        Initialize validation error.

        Args:
            message: Error message
            field: Name of the invalid field
            value: Invalid value provided
            suggestion: How to fix the error
        """
        details = {}
        if field:
            details['field'] = field
        if value is not None:
            details['value'] = str(value)

        super().__init__(
            message=message,
            error_code='VALIDATION_ERROR',
            details=details,
            suggestion=suggestion
        )


class InvalidInputError(ValidationError):
    """
    Raised when input is invalid.

    Example: Invalid phone number format, invalid email, etc.
    """

    def __init__(self, message: str, **kwargs):
        super().__init__(message, **kwargs)
        self.error_code = 'INVALID_INPUT'


class MissingRequiredFieldError(ValidationError):
    """
    Raised when a required field is missing.

    Example: API key not provided, required parameter missing, etc.
    """

    def __init__(self, message: str, **kwargs):
        super().__init__(message, **kwargs)
        self.error_code = 'MISSING_REQUIRED_FIELD'


class FormatError(ValidationError):
    """
    Raised when input format is incorrect.

    Example: JSON parsing error, invalid date format, etc.
    """

    def __init__(self, message: str, **kwargs):
        super().__init__(message, **kwargs)
        self.error_code = 'FORMAT_ERROR'


# ============================================================================
# Tool Errors
# ============================================================================

class ToolError(AgentException):
    """
    Base class for tool execution errors.

    Raised when a tool fails to execute properly.
    """

    def __init__(
        self,
        message: str,
        tool_name: Optional[str] = None,
        suggestion: Optional[str] = None
    ):
        """
        Initialize tool error.

        Args:
            message: Error message
            tool_name: Name of the tool that failed
            suggestion: How to fix the error
        """
        details = {}
        if tool_name:
            details['tool_name'] = tool_name

        super().__init__(
            message=message,
            error_code='TOOL_ERROR',
            details=details,
            suggestion=suggestion
        )


class PatternMatcherError(ToolError):
    """Raised when pattern matcher fails."""

    def __init__(self, message: str, **kwargs):
        super().__init__(message, tool_name='pattern_matcher', **kwargs)
        self.error_code = 'PATTERN_MATCHER_ERROR'


class DocFetcherError(ToolError):
    """Raised when doc fetcher fails."""

    def __init__(self, message: str, **kwargs):
        super().__init__(message, tool_name='doc_fetcher', **kwargs)
        self.error_code = 'DOC_FETCHER_ERROR'


class CodeGeneratorError(ToolError):
    """Raised when code generator fails."""

    def __init__(self, message: str, **kwargs):
        super().__init__(message, tool_name='code_generator', **kwargs)
        self.error_code = 'CODE_GENERATOR_ERROR'


# ============================================================================
# API Errors
# ============================================================================

class APIError(AgentException):
    """
    Base class for API-related errors.

    Raised when external API calls fail.
    """

    def __init__(
        self,
        message: str,
        api_name: Optional[str] = None,
        status_code: Optional[int] = None,
        suggestion: Optional[str] = None
    ):
        """
        Initialize API error.

        Args:
            message: Error message
            api_name: Name of the API (e.g., 'Claude', 'Twilio')
            status_code: HTTP status code if applicable
            suggestion: How to fix the error
        """
        details = {}
        if api_name:
            details['api_name'] = api_name
        if status_code:
            details['status_code'] = status_code

        super().__init__(
            message=message,
            error_code='API_ERROR',
            details=details,
            suggestion=suggestion
        )


class AuthenticationError(APIError):
    """
    Raised when API authentication fails.

    Example: Invalid API key, expired token, etc.
    """

    def __init__(self, message: str, **kwargs):
        if 'suggestion' not in kwargs:
            kwargs['suggestion'] = "Check your API key and ensure it's valid"
        super().__init__(message, **kwargs)
        self.error_code = 'AUTHENTICATION_ERROR'


class RateLimitError(APIError):
    """
    Raised when API rate limit is exceeded.

    This is a transient error - retrying after a delay may succeed.
    """

    def __init__(
        self,
        message: str,
        retry_after: Optional[int] = None,
        **kwargs
    ):
        """
        Initialize rate limit error.

        Args:
            message: Error message
            retry_after: Seconds to wait before retrying
            **kwargs: Additional arguments
        """
        if retry_after:
            if 'details' not in kwargs:
                kwargs['details'] = {}
            kwargs['details']['retry_after'] = retry_after

        if 'suggestion' not in kwargs:
            if retry_after:
                kwargs['suggestion'] = f"Wait {retry_after} seconds and try again"
            else:
                kwargs['suggestion'] = "Wait a moment and try again"

        super().__init__(message, **kwargs)
        self.error_code = 'RATE_LIMIT_ERROR'
        self.retry_after = retry_after


class ServiceUnavailableError(APIError):
    """
    Raised when API service is temporarily unavailable.

    This is a transient error - retrying may succeed.
    """

    def __init__(self, message: str, **kwargs):
        if 'suggestion' not in kwargs:
            kwargs['suggestion'] = "The service is temporarily unavailable. Please try again in a few moments."
        super().__init__(message, **kwargs)
        self.error_code = 'SERVICE_UNAVAILABLE'


# ============================================================================
# Network Errors
# ============================================================================

class NetworkError(AgentException):
    """
    Base class for network-related errors.

    Raised when network operations fail.
    """

    def __init__(
        self,
        message: str,
        url: Optional[str] = None,
        suggestion: Optional[str] = None
    ):
        """
        Initialize network error.

        Args:
            message: Error message
            url: URL that failed
            suggestion: How to fix the error
        """
        details = {}
        if url:
            details['url'] = url

        super().__init__(
            message=message,
            error_code='NETWORK_ERROR',
            details=details,
            suggestion=suggestion
        )


class TimeoutError(NetworkError):
    """
    Raised when a network request times out.

    This is a transient error - retrying may succeed.
    """

    def __init__(self, message: str, timeout: Optional[float] = None, **kwargs):
        if timeout:
            if 'details' not in kwargs:
                kwargs['details'] = {}
            kwargs['details']['timeout'] = timeout

        if 'suggestion' not in kwargs:
            kwargs['suggestion'] = "Check your internet connection and try again"

        super().__init__(message, **kwargs)
        self.error_code = 'TIMEOUT_ERROR'


class ConnectionError(NetworkError):
    """
    Raised when a network connection fails.

    This could be due to no internet, DNS failure, etc.
    """

    def __init__(self, message: str, **kwargs):
        if 'suggestion' not in kwargs:
            kwargs['suggestion'] = "Check your internet connection"

        super().__init__(message, **kwargs)
        self.error_code = 'CONNECTION_ERROR'


# ============================================================================
# Agent Runtime Errors
# ============================================================================

class AgentRuntimeError(AgentException):
    """
    Base class for agent runtime errors.

    Raised when the agent encounters a problem during execution.
    """
    pass


class MaxIterationsError(AgentRuntimeError):
    """
    Raised when agent reaches maximum iteration limit.

    This prevents infinite loops in the ReAct cycle.
    """

    def __init__(
        self,
        message: str = "Agent reached maximum reasoning steps",
        max_iterations: Optional[int] = None,
        suggestion: Optional[str] = None
    ):
        details = {}
        if max_iterations:
            details['max_iterations'] = max_iterations

        if not suggestion:
            suggestion = "Try breaking your request into smaller, simpler parts"

        super().__init__(
            message=message,
            error_code='MAX_ITERATIONS_ERROR',
            details=details,
            suggestion=suggestion
        )


class ContextError(AgentRuntimeError):
    """
    Raised when there's a problem with agent context management.

    Example: Context too large, context corrupted, etc.
    """

    def __init__(self, message: str, **kwargs):
        super().__init__(message, error_code='CONTEXT_ERROR', **kwargs)


# ============================================================================
# Helper Functions
# ============================================================================

def is_transient_error(error: Exception) -> bool:
    """
    Determine if an error is transient (worth retrying).

    Transient errors are temporary failures that may succeed on retry:
    - Network timeouts
    - Rate limits
    - Service unavailable

    Permanent errors won't succeed on retry:
    - Authentication failures
    - Validation errors
    - Missing resources

    Args:
        error: The exception to check

    Returns:
        True if the error is transient and worth retrying

    Example:
        try:
            call_api()
        except Exception as e:
            if is_transient_error(e):
                # Retry
                retry_call_api()
            else:
                # Don't retry, handle the error
                handle_permanent_error(e)
    """
    transient_types = (
        TimeoutError,
        ConnectionError,
        RateLimitError,
        ServiceUnavailableError,
    )

    return isinstance(error, transient_types)


def get_user_friendly_message(error: Exception) -> str:
    """
    Get a user-friendly error message.

    Converts technical errors into messages users can understand.

    Args:
        error: The exception

    Returns:
        User-friendly error message

    Example:
        try:
            process_request()
        except Exception as e:
            message = get_user_friendly_message(e)
            display_to_user(message)
    """
    # If it's our custom exception, use its message
    if isinstance(error, AgentException):
        return error.message

    # Map common exception types to friendly messages
    friendly_messages = {
        ValueError: "Invalid input provided",
        KeyError: "Required information is missing",
        FileNotFoundError: "Required file not found",
        PermissionError: "Permission denied",
    }

    error_type = type(error)
    if error_type in friendly_messages:
        return friendly_messages[error_type]

    # Default: use the error message but sanitize it
    message = str(error)

    # Remove file paths that might leak system info
    import re
    message = re.sub(r'/[\w/]+/', '.../', message)

    return f"An error occurred: {message}"


# Export all exceptions
__all__ = [
    # Base
    'AgentException',
    # Validation
    'ValidationError',
    'InvalidInputError',
    'MissingRequiredFieldError',
    'FormatError',
    # Tools
    'ToolError',
    'PatternMatcherError',
    'DocFetcherError',
    'CodeGeneratorError',
    # API
    'APIError',
    'AuthenticationError',
    'RateLimitError',
    'ServiceUnavailableError',
    # Network
    'NetworkError',
    'TimeoutError',
    'ConnectionError',
    # Runtime
    'AgentRuntimeError',
    'MaxIterationsError',
    'ContextError',
    # Helpers
    'is_transient_error',
    'get_user_friendly_message',
]
