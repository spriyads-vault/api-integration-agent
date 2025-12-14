"""
Utilities Package

This package provides utility modules for error handling, validation, and retry logic.

Modules:
- exceptions: Custom exception hierarchy
- retry: Retry logic with exponential backoff
- validators: Input validation functions

Quick Start:

Error Handling:
    from src.utils.exceptions import ValidationError, APIError
    from src.utils.exceptions import get_user_friendly_message

    try:
        process_request(data)
    except ValidationError as e:
        print(f"Invalid input: {e.message}")
    except APIError as e:
        print(f"API error: {e.message}")
        if e.suggestion:
            print(f"Try: {e.suggestion}")

Retry Logic:
    from src.utils.retry import retry_with_backoff, retry_api_call

    @retry_with_backoff(max_attempts=3)
    def fetch_data():
        return requests.get(url)

    # Or as a function
    result = retry_api_call(
        lambda: client.call_api(),
        api_name="Claude"
    )

Validation:
    from src.utils.validators import (
        validate_non_empty,
        validate_user_query,
        validate_api_key
    )

    validate_non_empty(user_input, field='query')
    validate_user_query(query, max_length=1000)
    validate_api_key(api_key, key_name='ANTHROPIC_API_KEY')
"""

from .exceptions import *
from .retry import *
from .validators import *

__all__ = [
    # From exceptions
    'AgentException',
    'ValidationError',
    'InvalidInputError',
    'MissingRequiredFieldError',
    'FormatError',
    'ToolError',
    'PatternMatcherError',
    'DocFetcherError',
    'CodeGeneratorError',
    'APIError',
    'AuthenticationError',
    'RateLimitError',
    'ServiceUnavailableError',
    'NetworkError',
    'TimeoutError',
    'ConnectionError',
    'AgentRuntimeError',
    'MaxIterationsError',
    'ContextError',
    'is_transient_error',
    'get_user_friendly_message',
    # From retry
    'RetryConfig',
    'retry_with_backoff',
    'retry_operation',
    'retry_api_call',
    'retry_network_request',
    'calculate_backoff',
    'with_timeout',
    # From validators
    'validate_non_empty',
    'validate_string_length',
    'validate_type',
    'validate_range',
    'validate_in_choices',
    'validate_format',
    'validate_email',
    'validate_url',
    'validate_api_key',
    'validate_model_name',
    'validate_max_tokens',
    'validate_user_query',
    'sanitize_user_input',
    'validate_agent_config',
    'validate_code_generation_params',
]
