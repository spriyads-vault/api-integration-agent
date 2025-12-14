"""
Input Validation Utilities

This module provides functions for validating user inputs and data.
Validation happens at system boundaries to ensure data quality and security.

Key Principles:
- Validate early (at input boundaries)
- Provide clear error messages
- Suggest fixes when possible
- Don't trust external data

Usage:
    from src.utils.validators import (
        validate_non_empty,
        validate_string_length,
        validate_api_key
    )

    # Validate user input
    validate_non_empty(user_query, field='query')
    validate_string_length(user_query, max_length=1000, field='query')

    # Validate API key
    validate_api_key(api_key, key_name='ANTHROPIC_API_KEY')
"""

import re
from typing import Optional, Any, List
from src.utils.exceptions import (
    InvalidInputError,
    MissingRequiredFieldError,
    FormatError,
)


# ============================================================================
# Basic Validation
# ============================================================================

def validate_non_empty(
    value: Any,
    field: str = "value",
    error_message: Optional[str] = None
) -> None:
    """
    Validate that a value is not None or empty.

    Args:
        value: Value to validate
        field: Name of the field being validated
        error_message: Custom error message (optional)

    Raises:
        MissingRequiredFieldError: If value is None or empty

    Example:
        validate_non_empty(user_query, field='query')
        validate_non_empty(api_key, field='ANTHROPIC_API_KEY')
    """
    if value is None:
        raise MissingRequiredFieldError(
            error_message or f"{field} is required",
            field=field,
            suggestion=f"Please provide a {field}"
        )

    # Check for empty strings, lists, dicts, etc.
    if hasattr(value, '__len__') and len(value) == 0:
        raise InvalidInputError(
            error_message or f"{field} cannot be empty",
            field=field,
            value=value,
            suggestion=f"Please provide a non-empty {field}"
        )


def validate_string_length(
    value: str,
    min_length: Optional[int] = None,
    max_length: Optional[int] = None,
    field: str = "value"
) -> None:
    """
    Validate string length constraints.

    Args:
        value: String to validate
        min_length: Minimum allowed length (inclusive)
        max_length: Maximum allowed length (inclusive)
        field: Name of the field being validated

    Raises:
        InvalidInputError: If string length is invalid

    Example:
        validate_string_length(query, min_length=1, max_length=1000, field='query')
        validate_string_length(api_key, min_length=20, field='API key')
    """
    if not isinstance(value, str):
        raise InvalidInputError(
            f"{field} must be a string",
            field=field,
            value=type(value).__name__
        )

    length = len(value)

    if min_length is not None and length < min_length:
        raise InvalidInputError(
            f"{field} must be at least {min_length} characters (got {length})",
            field=field,
            value=f"{length} characters",
            suggestion=f"Provide at least {min_length} characters"
        )

    if max_length is not None and length > max_length:
        raise InvalidInputError(
            f"{field} must be at most {max_length} characters (got {length})",
            field=field,
            value=f"{length} characters",
            suggestion=f"Reduce to {max_length} characters or less"
        )


def validate_type(
    value: Any,
    expected_type: type,
    field: str = "value"
) -> None:
    """
    Validate that a value is of the expected type.

    Args:
        value: Value to validate
        expected_type: Expected Python type
        field: Name of the field being validated

    Raises:
        InvalidInputError: If type doesn't match

    Example:
        validate_type(max_tokens, int, field='max_tokens')
        validate_type(api_config, dict, field='api_config')
    """
    if not isinstance(value, expected_type):
        raise InvalidInputError(
            f"{field} must be of type {expected_type.__name__} (got {type(value).__name__})",
            field=field,
            value=type(value).__name__,
            suggestion=f"Provide a {expected_type.__name__}"
        )


def validate_range(
    value: float,
    min_value: Optional[float] = None,
    max_value: Optional[float] = None,
    field: str = "value"
) -> None:
    """
    Validate that a numeric value is within a range.

    Args:
        value: Number to validate
        min_value: Minimum allowed value (inclusive)
        max_value: Maximum allowed value (inclusive)
        field: Name of the field being validated

    Raises:
        InvalidInputError: If value is out of range

    Example:
        validate_range(temperature, min_value=0.0, max_value=1.0, field='temperature')
        validate_range(max_iterations, min_value=1, max_value=100, field='max_iterations')
    """
    if not isinstance(value, (int, float)):
        raise InvalidInputError(
            f"{field} must be a number",
            field=field,
            value=type(value).__name__
        )

    if min_value is not None and value < min_value:
        raise InvalidInputError(
            f"{field} must be at least {min_value} (got {value})",
            field=field,
            value=value,
            suggestion=f"Use a value >= {min_value}"
        )

    if max_value is not None and value > max_value:
        raise InvalidInputError(
            f"{field} must be at most {max_value} (got {value})",
            field=field,
            value=value,
            suggestion=f"Use a value <= {max_value}"
        )


def validate_in_choices(
    value: Any,
    choices: List[Any],
    field: str = "value"
) -> None:
    """
    Validate that a value is one of the allowed choices.

    Args:
        value: Value to validate
        choices: List of allowed values
        field: Name of the field being validated

    Raises:
        InvalidInputError: If value is not in choices

    Example:
        validate_in_choices(model, ['gpt-4', 'gpt-3.5-turbo'], field='model')
        validate_in_choices(log_level, ['DEBUG', 'INFO', 'WARNING'], field='log_level')
    """
    if value not in choices:
        raise InvalidInputError(
            f"{field} must be one of {choices} (got {value})",
            field=field,
            value=value,
            suggestion=f"Choose from: {', '.join(map(str, choices))}"
        )


# ============================================================================
# Format Validation
# ============================================================================

def validate_format(
    value: str,
    pattern: str,
    field: str = "value",
    format_name: str = "expected format"
) -> None:
    """
    Validate that a string matches a regex pattern.

    Args:
        value: String to validate
        pattern: Regex pattern
        field: Name of the field being validated
        format_name: Description of the expected format

    Raises:
        FormatError: If value doesn't match pattern

    Example:
        validate_format(email, r'^[\w\.-]+@[\w\.-]+\.\w+$', field='email', format_name='email address')
        validate_format(api_key, r'^sk-ant-\w+$', field='API key', format_name='Anthropic API key format')
    """
    if not isinstance(value, str):
        raise FormatError(
            f"{field} must be a string",
            field=field,
            value=type(value).__name__
        )

    if not re.match(pattern, value):
        raise FormatError(
            f"{field} is not in valid {format_name}",
            field=field,
            value=value[:20] + "..." if len(value) > 20 else value,
            suggestion=f"Expected {format_name}"
        )


def validate_email(value: str, field: str = "email") -> None:
    """
    Validate email address format.

    Args:
        value: Email to validate
        field: Name of the field being validated

    Raises:
        FormatError: If email format is invalid

    Example:
        validate_email(user_email, field='email')
    """
    # Simple email validation regex
    # Note: This is a basic check. For production, consider using email-validator library
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'

    validate_format(
        value,
        pattern,
        field=field,
        format_name="email address (e.g., user@example.com)"
    )


def validate_url(value: str, field: str = "url") -> None:
    """
    Validate URL format.

    Args:
        value: URL to validate
        field: Name of the field being validated

    Raises:
        FormatError: If URL format is invalid

    Example:
        validate_url(docs_url, field='documentation URL')
    """
    # Basic URL validation
    pattern = r'^https?://[^\s/$.?#].[^\s]*$'

    validate_format(
        value,
        pattern,
        field=field,
        format_name="URL (e.g., https://example.com)"
    )


# ============================================================================
# API-Specific Validation
# ============================================================================

def validate_api_key(
    value: str,
    key_name: str = "API key",
    min_length: int = 10
) -> None:
    """
    Validate API key format.

    Args:
        value: API key to validate
        key_name: Name of the API key (for error messages)
        min_length: Minimum length for the key

    Raises:
        InvalidInputError: If API key is invalid

    Example:
        validate_api_key(api_key, key_name='ANTHROPIC_API_KEY')
        validate_api_key(stripe_key, key_name='STRIPE_API_KEY', min_length=20)
    """
    validate_non_empty(value, field=key_name)
    validate_string_length(value, min_length=min_length, field=key_name)

    # Check for common mistakes
    if value.startswith('your-') or value == 'your-api-key-here':
        raise InvalidInputError(
            f"{key_name} appears to be a placeholder",
            field=key_name,
            value=value,
            suggestion="Replace with your actual API key"
        )

    # Warn if key looks suspicious (e.g., contains spaces)
    if ' ' in value:
        raise InvalidInputError(
            f"{key_name} should not contain spaces",
            field=key_name,
            value=value,
            suggestion="Remove any spaces from the API key"
        )


def validate_model_name(
    value: str,
    allowed_models: Optional[List[str]] = None,
    field: str = "model"
) -> None:
    """
    Validate model name.

    Args:
        value: Model name to validate
        allowed_models: List of allowed model names (None = any)
        field: Name of the field being validated

    Raises:
        InvalidInputError: If model name is invalid

    Example:
        validate_model_name(
            model,
            allowed_models=['claude-sonnet-4-5-20250929', 'claude-opus-4-5-20251101'],
            field='model'
        )
    """
    validate_non_empty(value, field=field)

    if allowed_models and value not in allowed_models:
        raise InvalidInputError(
            f"Invalid {field}: {value}",
            field=field,
            value=value,
            suggestion=f"Choose from: {', '.join(allowed_models)}"
        )


def validate_max_tokens(
    value: int,
    field: str = "max_tokens"
) -> None:
    """
    Validate max_tokens parameter.

    Args:
        value: Max tokens value to validate
        field: Name of the field being validated

    Raises:
        InvalidInputError: If max_tokens is invalid

    Example:
        validate_max_tokens(max_tokens)
    """
    validate_type(value, int, field=field)
    validate_range(value, min_value=1, max_value=200000, field=field)


# ============================================================================
# User Query Validation
# ============================================================================

def validate_user_query(
    query: str,
    min_length: int = 1,
    max_length: int = 10000
) -> None:
    """
    Validate user query input.

    Args:
        query: User query to validate
        min_length: Minimum query length
        max_length: Maximum query length

    Raises:
        ValidationError: If query is invalid

    Example:
        validate_user_query(user_request)
    """
    validate_non_empty(query, field='query')
    validate_type(query, str, field='query')
    validate_string_length(
        query,
        min_length=min_length,
        max_length=max_length,
        field='query'
    )

    # Check for potentially harmful input
    if query.strip() == '':
        raise InvalidInputError(
            "Query cannot be only whitespace",
            field='query',
            value=query,
            suggestion="Provide a meaningful query"
        )


def sanitize_user_input(text: str) -> str:
    """
    Sanitize user input by removing potentially harmful content.

    This is a basic sanitization. For more robust protection,
    consider using libraries like bleach.

    Args:
        text: Text to sanitize

    Returns:
        Sanitized text

    Example:
        safe_text = sanitize_user_input(user_input)
    """
    if not isinstance(text, str):
        return str(text)

    # Remove control characters (except newline and tab)
    text = ''.join(char for char in text if char.isprintable() or char in '\n\t')

    # Limit consecutive whitespace
    text = re.sub(r'\s+', ' ', text)

    # Trim
    text = text.strip()

    return text


# ============================================================================
# Composite Validation
# ============================================================================

def validate_agent_config(
    api_key: Optional[str] = None,
    model: Optional[str] = None,
    max_tokens: Optional[int] = None,
    max_iterations: Optional[int] = None
) -> None:
    """
    Validate agent configuration parameters.

    Args:
        api_key: API key to validate
        model: Model name to validate
        max_tokens: Max tokens to validate
        max_iterations: Max iterations to validate

    Raises:
        ValidationError: If any parameter is invalid

    Example:
        validate_agent_config(
            api_key=key,
            model='claude-sonnet-4-5-20250929',
            max_tokens=4096,
            max_iterations=10
        )
    """
    if api_key is not None:
        validate_api_key(api_key, key_name='ANTHROPIC_API_KEY')

    if model is not None:
        validate_non_empty(model, field='model')

    if max_tokens is not None:
        validate_max_tokens(max_tokens)

    if max_iterations is not None:
        validate_type(max_iterations, int, field='max_iterations')
        validate_range(
            max_iterations,
            min_value=1,
            max_value=100,
            field='max_iterations'
        )


def validate_code_generation_params(
    api_name: str,
    use_case: str
) -> None:
    """
    Validate code generation parameters.

    Args:
        api_name: API name to validate
        use_case: Use case to validate

    Raises:
        ValidationError: If parameters are invalid

    Example:
        validate_code_generation_params(api_name='Twilio', use_case='send SMS')
    """
    validate_non_empty(api_name, field='api_name')
    validate_string_length(api_name, max_length=100, field='api_name')

    validate_non_empty(use_case, field='use_case')
    validate_string_length(use_case, max_length=500, field='use_case')


# Export public API
__all__ = [
    # Basic validation
    'validate_non_empty',
    'validate_string_length',
    'validate_type',
    'validate_range',
    'validate_in_choices',
    # Format validation
    'validate_format',
    'validate_email',
    'validate_url',
    # API validation
    'validate_api_key',
    'validate_model_name',
    'validate_max_tokens',
    # User input
    'validate_user_query',
    'sanitize_user_input',
    # Composite validation
    'validate_agent_config',
    'validate_code_generation_params',
]
