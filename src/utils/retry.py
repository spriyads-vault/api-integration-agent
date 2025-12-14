"""
Retry Logic with Exponential Backoff

This module provides decorators and functions for retrying operations
that may fail transiently (network issues, rate limits, etc.).

Key Features:
- Exponential backoff (wait longer between each retry)
- Configurable retry limits
- Selective retrying (only retry transient errors)
- Logging of retry attempts
- Timeout protection

Usage:
    from src.utils.retry import retry_with_backoff, RetryConfig

    # As a decorator
    @retry_with_backoff(max_attempts=3)
    def fetch_data(url):
        response = requests.get(url)
        return response.json()

    # As a function
    result = retry_with_backoff(
        lambda: risky_operation(),
        max_attempts=5,
        backoff_factor=2.0
    )

Exponential Backoff Explained:
    Attempt 1: Execute immediately
    Attempt 2: Wait 1 second, then retry
    Attempt 3: Wait 2 seconds, then retry
    Attempt 4: Wait 4 seconds, then retry
    Attempt 5: Wait 8 seconds, then retry

    Each wait is: backoff_factor ^ (attempt - 1)
"""

import time
import logging
import functools
from typing import Callable, Optional, Tuple, Type, Any
from dataclasses import dataclass

from src.utils.exceptions import (
    is_transient_error,
    RateLimitError,
    TimeoutError as AgentTimeoutError,
    ConnectionError as AgentConnectionError,
)

logger = logging.getLogger(__name__)


# ============================================================================
# Configuration
# ============================================================================

@dataclass
class RetryConfig:
    """
    Configuration for retry behavior.

    Attributes:
        max_attempts: Maximum number of attempts (including first try)
        backoff_factor: Multiplier for exponential backoff (default: 2.0)
        max_backoff: Maximum wait time between retries in seconds
        jitter: Add randomness to backoff to avoid thundering herd
        retry_exceptions: Tuple of exception types to retry
    """

    max_attempts: int = 3
    backoff_factor: float = 2.0
    max_backoff: float = 60.0
    jitter: bool = True
    retry_exceptions: Tuple[Type[Exception], ...] = (
        RateLimitError,
        AgentTimeoutError,
        AgentConnectionError,
    )

    def __post_init__(self):
        """Validate configuration."""
        if self.max_attempts < 1:
            raise ValueError("max_attempts must be at least 1")
        if self.backoff_factor < 1.0:
            raise ValueError("backoff_factor must be at least 1.0")
        if self.max_backoff < 0:
            raise ValueError("max_backoff must be non-negative")


# ============================================================================
# Backoff Calculation
# ============================================================================

def calculate_backoff(
    attempt: int,
    backoff_factor: float = 2.0,
    max_backoff: float = 60.0,
    jitter: bool = True
) -> float:
    """
    Calculate backoff time for a retry attempt.

    Uses exponential backoff: wait = backoff_factor ^ (attempt - 1)

    Args:
        attempt: Which attempt this is (1-indexed)
        backoff_factor: Multiplier for exponential growth
        max_backoff: Maximum wait time in seconds
        jitter: Add random jitter to prevent thundering herd

    Returns:
        Seconds to wait before retrying

    Example:
        With backoff_factor=2.0:
        - Attempt 1: 0 seconds (no wait before first try)
        - Attempt 2: 1 second
        - Attempt 3: 2 seconds
        - Attempt 4: 4 seconds
        - Attempt 5: 8 seconds
    """
    if attempt <= 1:
        return 0.0

    # Exponential backoff: 2^0, 2^1, 2^2, 2^3...
    wait_time = backoff_factor ** (attempt - 2)

    # Cap at max_backoff
    wait_time = min(wait_time, max_backoff)

    # Add jitter (randomness) to prevent synchronized retries
    if jitter:
        import random
        # Add +/- 25% randomness
        jitter_amount = wait_time * 0.25
        wait_time += random.uniform(-jitter_amount, jitter_amount)
        wait_time = max(0.0, wait_time)  # Ensure non-negative

    return wait_time


# ============================================================================
# Retry Decorator
# ============================================================================

def retry_with_backoff(
    func: Optional[Callable] = None,
    *,
    max_attempts: int = 3,
    backoff_factor: float = 2.0,
    max_backoff: float = 60.0,
    jitter: bool = True,
    retry_on: Optional[Tuple[Type[Exception], ...]] = None,
    on_retry: Optional[Callable[[Exception, int], None]] = None
) -> Callable:
    """
    Decorator to retry a function with exponential backoff.

    Args:
        func: Function to decorate (when used without parameters)
        max_attempts: Maximum number of attempts
        backoff_factor: Exponential backoff multiplier
        max_backoff: Maximum wait time between retries
        jitter: Add randomness to backoff
        retry_on: Tuple of exception types to retry (None = all transient errors)
        on_retry: Callback called on each retry: on_retry(exception, attempt)

    Returns:
        Decorated function

    Usage:
        # With default settings
        @retry_with_backoff
        def my_function():
            ...

        # With custom settings
        @retry_with_backoff(max_attempts=5, backoff_factor=3.0)
        def my_function():
            ...

        # As a function wrapper
        result = retry_with_backoff(risky_function, max_attempts=3)()
    """

    def decorator(f: Callable) -> Callable:
        @functools.wraps(f)
        def wrapper(*args, **kwargs):
            # Determine which exceptions to retry
            exceptions_to_retry = retry_on or (
                RateLimitError,
                AgentTimeoutError,
                AgentConnectionError,
            )

            last_exception = None

            for attempt in range(1, max_attempts + 1):
                try:
                    # Attempt the function call
                    return f(*args, **kwargs)

                except exceptions_to_retry as e:
                    last_exception = e

                    # Check if we should retry
                    if attempt >= max_attempts:
                        # No more attempts left
                        logger.warning(
                            f"Function {f.__name__} failed after {max_attempts} attempts: {e}"
                        )
                        raise

                    # Calculate backoff
                    wait_time = calculate_backoff(
                        attempt + 1,  # Next attempt
                        backoff_factor,
                        max_backoff,
                        jitter
                    )

                    # Log retry
                    logger.info(
                        f"Function {f.__name__} failed (attempt {attempt}/{max_attempts}): {e}. "
                        f"Retrying in {wait_time:.2f}s..."
                    )

                    # Call retry callback if provided
                    if on_retry:
                        on_retry(e, attempt)

                    # Wait before retry
                    time.sleep(wait_time)

                except Exception as e:
                    # Non-retryable exception
                    logger.error(
                        f"Function {f.__name__} failed with non-retryable error: {e}"
                    )
                    raise

            # Should never reach here, but just in case
            if last_exception:
                raise last_exception

        return wrapper

    # Handle both @retry_with_backoff and @retry_with_backoff(...)
    if func is None:
        # Called with parameters: @retry_with_backoff(max_attempts=5)
        return decorator
    else:
        # Called without parameters: @retry_with_backoff
        return decorator(func)


# ============================================================================
# Retry Function
# ============================================================================

def retry_operation(
    operation: Callable,
    config: Optional[RetryConfig] = None,
    operation_name: str = "operation"
) -> Any:
    """
    Retry an operation with the given configuration.

    This is a more flexible alternative to the decorator.

    Args:
        operation: Callable to execute
        config: Retry configuration (uses defaults if None)
        operation_name: Name for logging

    Returns:
        Result of the operation

    Raises:
        Exception: The last exception if all retries fail

    Example:
        config = RetryConfig(max_attempts=5, backoff_factor=3.0)
        result = retry_operation(
            lambda: fetch_data(url),
            config=config,
            operation_name="fetch_data"
        )
    """
    if config is None:
        config = RetryConfig()

    last_exception = None

    for attempt in range(1, config.max_attempts + 1):
        try:
            # Attempt the operation
            logger.debug(f"Attempting {operation_name} (attempt {attempt}/{config.max_attempts})")
            return operation()

        except config.retry_exceptions as e:
            last_exception = e

            # Check if we should retry
            if attempt >= config.max_attempts:
                logger.warning(
                    f"{operation_name} failed after {config.max_attempts} attempts: {e}"
                )
                raise

            # Calculate backoff
            wait_time = calculate_backoff(
                attempt + 1,
                config.backoff_factor,
                config.max_backoff,
                config.jitter
            )

            # Log retry
            logger.info(
                f"{operation_name} failed (attempt {attempt}/{config.max_attempts}): {e}. "
                f"Retrying in {wait_time:.2f}s..."
            )

            # Handle rate limit special case
            if isinstance(e, RateLimitError) and hasattr(e, 'retry_after'):
                # Use the server's suggested retry time
                wait_time = max(wait_time, e.retry_after)
                logger.info(f"Rate limit hit. Server suggests waiting {e.retry_after}s")

            # Wait before retry
            time.sleep(wait_time)

        except Exception as e:
            # Non-retryable exception
            logger.error(f"{operation_name} failed with non-retryable error: {e}")
            raise

    # Should never reach here, but just in case
    if last_exception:
        raise last_exception


# ============================================================================
# Specific Retry Functions
# ============================================================================

def retry_api_call(
    api_call: Callable,
    api_name: str = "API"
) -> Any:
    """
    Retry an API call with sensible defaults.

    API calls often fail due to:
    - Rate limits
    - Network issues
    - Temporary service outages

    Args:
        api_call: The API call function
        api_name: Name of the API for logging

    Returns:
        API call result

    Example:
        response = retry_api_call(
            lambda: client.messages.create(...),
            api_name="Claude API"
        )
    """
    config = RetryConfig(
        max_attempts=5,
        backoff_factor=2.0,
        max_backoff=30.0,
        jitter=True,
        retry_exceptions=(
            RateLimitError,
            AgentTimeoutError,
            AgentConnectionError,
        )
    )

    return retry_operation(
        api_call,
        config=config,
        operation_name=f"{api_name} call"
    )


def retry_network_request(
    request: Callable,
    url: str = "URL"
) -> Any:
    """
    Retry a network request with sensible defaults.

    Network requests may fail due to:
    - Connection timeouts
    - DNS failures
    - Temporary network issues

    Args:
        request: The request function
        url: URL being requested (for logging)

    Returns:
        Request result

    Example:
        response = retry_network_request(
            lambda: requests.get(url, timeout=10),
            url=url
        )
    """
    config = RetryConfig(
        max_attempts=3,
        backoff_factor=2.0,
        max_backoff=10.0,
        jitter=True,
        retry_exceptions=(
            AgentTimeoutError,
            AgentConnectionError,
        )
    )

    return retry_operation(
        request,
        config=config,
        operation_name=f"Network request to {url}"
    )


# ============================================================================
# Utility Functions
# ============================================================================

def with_timeout(timeout_seconds: float):
    """
    Decorator to add timeout protection to a function.

    Args:
        timeout_seconds: Maximum execution time in seconds

    Returns:
        Decorated function that raises TimeoutError if exceeded

    Note: This uses signal on Unix systems. For cross-platform
    timeout support, consider using threading or asyncio.

    Example:
        @with_timeout(5.0)
        def slow_operation():
            time.sleep(10)  # Will raise TimeoutError after 5 seconds
    """
    import signal

    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            def timeout_handler(signum, frame):
                raise AgentTimeoutError(
                    f"Function {func.__name__} exceeded timeout of {timeout_seconds}s"
                )

            # Set alarm
            old_handler = signal.signal(signal.SIGALRM, timeout_handler)
            signal.alarm(int(timeout_seconds))

            try:
                result = func(*args, **kwargs)
            finally:
                # Cancel alarm and restore handler
                signal.alarm(0)
                signal.signal(signal.SIGALRM, old_handler)

            return result

        return wrapper

    return decorator


# Export public API
__all__ = [
    'RetryConfig',
    'retry_with_backoff',
    'retry_operation',
    'retry_api_call',
    'retry_network_request',
    'calculate_backoff',
    'with_timeout',
]
