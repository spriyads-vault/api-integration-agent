### Error Handling Guide

Comprehensive guide for error handling in the API Integration Agent.

## Overview

This guide covers:
1. Custom exception hierarchy
2. Retry logic with exponential backoff
3. Input validation
4. Best practices
5. Integration examples

## Table of Contents

- [Exception Hierarchy](#exception-hierarchy)
- [Retry Logic](#retry-logic)
- [Input Validation](#input-validation)
- [Error Handling Patterns](#error-handling-patterns)
- [Integration Examples](#integration-examples)
- [Best Practices](#best-practices)

---

## Exception Hierarchy

We use custom exceptions to provide context about what went wrong.

### Base Exception

```python
from src.utils.exceptions import AgentException

try:
    # Some operation
    process_request()
except AgentException as e:
    # Catch any agent-specific error
    print(f"Error: {e.message}")
    print(f"Code: {e.error_code}")
    print(f"Suggestion: {e.suggestion}")

    # Convert to dict for API responses
    error_dict = e.to_dict()
```

### Exception Types

**Validation Errors** (user input problems):
```python
from src.utils.exceptions import (
    ValidationError,
    InvalidInputError,
    MissingRequiredFieldError,
    FormatError
)

# Invalid input
raise InvalidInputError(
    "Phone number must start with '+'",
    field='phone',
    value=phone,
    suggestion="Add '+' prefix (e.g., '+14155551234')"
)

# Missing required field
raise MissingRequiredFieldError(
    "API key is required",
    field='ANTHROPIC_API_KEY',
    suggestion="Set ANTHROPIC_API_KEY environment variable"
)

# Format error
raise FormatError(
    "Invalid email format",
    field='email',
    value=email,
    suggestion="Use format: user@example.com"
)
```

**Tool Errors** (tool execution failures):
```python
from src.utils.exceptions import (
    ToolError,
    PatternMatcherError,
    DocFetcherError,
    CodeGeneratorError
)

# Pattern matcher failed
raise PatternMatcherError(
    "Failed to match user query to any API",
    suggestion="Try being more specific about what you want to do"
)

# Doc fetcher failed
raise DocFetcherError(
    "Failed to fetch documentation",
    suggestion="Check your internet connection"
)

# Code generator failed
raise CodeGeneratorError(
    "Failed to generate code for unknown API",
    suggestion="Use a supported API (Twilio, Stripe, SendGrid, Slack, GitHub)"
)
```

**API Errors** (external API failures):
```python
from src.utils.exceptions import (
    APIError,
    AuthenticationError,
    RateLimitError,
    ServiceUnavailableError
)

# Authentication failed
raise AuthenticationError(
    "Invalid API key",
    api_name="Claude",
    suggestion="Check your ANTHROPIC_API_KEY environment variable"
)

# Rate limit exceeded
raise RateLimitError(
    "API rate limit exceeded",
    api_name="Claude",
    retry_after=60,
    suggestion="Wait 60 seconds and try again"
)

# Service unavailable
raise ServiceUnavailableError(
    "Claude API is temporarily unavailable",
    api_name="Claude",
    suggestion="Try again in a few moments"
)
```

**Network Errors** (network/connectivity issues):
```python
from src.utils.exceptions import (
    NetworkError,
    TimeoutError,
    ConnectionError
)

# Timeout
raise TimeoutError(
    "Request timed out after 30 seconds",
    url=url,
    timeout=30.0,
    suggestion="Check your internet connection"
)

# Connection error
raise ConnectionError(
    "Failed to connect to server",
    url=url,
    suggestion="Check your internet connection and try again"
)
```

**Agent Runtime Errors** (agent execution issues):
```python
from src.utils.exceptions import (
    MaxIterationsError,
    ContextError
)

# Max iterations exceeded
raise MaxIterationsError(
    max_iterations=10,
    suggestion="Try breaking your request into smaller parts"
)

# Context error
raise ContextError(
    "Conversation context too large",
    suggestion="Clear conversation history and start fresh"
)
```

### Exception Utilities

```python
from src.utils.exceptions import (
    is_transient_error,
    get_user_friendly_message
)

# Check if error is transient (worth retrying)
try:
    call_api()
except Exception as e:
    if is_transient_error(e):
        # Retry
        retry_call_api()
    else:
        # Don't retry
        handle_permanent_error(e)

# Get user-friendly message
try:
    process_data()
except Exception as e:
    friendly_msg = get_user_friendly_message(e)
    show_to_user(friendly_msg)
```

---

## Retry Logic

Automatic retry with exponential backoff for transient failures.

### Basic Usage

**As a decorator:**
```python
from src.utils.retry import retry_with_backoff

@retry_with_backoff(max_attempts=3)
def fetch_data(url):
    response = requests.get(url, timeout=10)
    return response.json()

# Automatically retries on transient errors
data = fetch_data("https://api.example.com/data")
```

**As a function wrapper:**
```python
from src.utils.retry import retry_with_backoff

def risky_operation():
    # May fail transiently
    return call_external_api()

# Wrap the call
result = retry_with_backoff(risky_operation, max_attempts=5)()
```

### Advanced Configuration

```python
from src.utils.retry import retry_with_backoff

@retry_with_backoff(
    max_attempts=5,
    backoff_factor=3.0,  # Wait longer between retries
    max_backoff=60.0,    # Cap wait time at 60 seconds
    jitter=True,         # Add randomness to prevent thundering herd
    retry_on=(TimeoutError, ConnectionError),  # Only retry these
    on_retry=lambda e, attempt: print(f"Retry {attempt}: {e}")
)
def fetch_with_retry():
    return requests.get(url)
```

### Retry Configuration

```python
from src.utils.retry import RetryConfig, retry_operation

config = RetryConfig(
    max_attempts=5,
    backoff_factor=2.0,
    max_backoff=30.0,
    jitter=True,
    retry_exceptions=(
        RateLimitError,
        TimeoutError,
        ConnectionError
    )
)

result = retry_operation(
    lambda: call_api(),
    config=config,
    operation_name="API call"
)
```

### Specialized Retry Functions

**API calls:**
```python
from src.utils.retry import retry_api_call

response = retry_api_call(
    lambda: client.messages.create(...),
    api_name="Claude API"
)
```

**Network requests:**
```python
from src.utils.retry import retry_network_request

response = retry_network_request(
    lambda: requests.get(url, timeout=10),
    url=url
)
```

### Exponential Backoff Explained

```
Attempt 1: Execute immediately
Attempt 2: Wait 1 second, retry
Attempt 3: Wait 2 seconds, retry
Attempt 4: Wait 4 seconds, retry
Attempt 5: Wait 8 seconds, retry
```

Each wait is: `backoff_factor ^ (attempt - 1)`

With `backoff_factor=2.0`:
- Attempt 2: 2^0 = 1 second
- Attempt 3: 2^1 = 2 seconds
- Attempt 4: 2^2 = 4 seconds
- Attempt 5: 2^3 = 8 seconds

**Jitter** adds randomness (±25%) to prevent synchronized retries.

---

## Input Validation

Validate inputs at system boundaries.

### Basic Validation

```python
from src.utils.validators import (
    validate_non_empty,
    validate_string_length,
    validate_type,
    validate_range,
    validate_in_choices
)

# Non-empty check
validate_non_empty(user_query, field='query')

# String length
validate_string_length(
    user_query,
    min_length=1,
    max_length=1000,
    field='query'
)

# Type check
validate_type(max_tokens, int, field='max_tokens')

# Numeric range
validate_range(
    temperature,
    min_value=0.0,
    max_value=1.0,
    field='temperature'
)

# Choice validation
validate_in_choices(
    model,
    ['claude-sonnet-4-5', 'claude-opus-4-5'],
    field='model'
)
```

### Format Validation

```python
from src.utils.validators import (
    validate_format,
    validate_email,
    validate_url
)

# Custom format (regex)
validate_format(
    api_key,
    r'^sk-ant-\w+$',
    field='API key',
    format_name='Anthropic API key format'
)

# Email
validate_email(user_email, field='email')

# URL
validate_url(docs_url, field='documentation URL')
```

### API-Specific Validation

```python
from src.utils.validators import (
    validate_api_key,
    validate_model_name,
    validate_max_tokens
)

# API key
validate_api_key(
    api_key,
    key_name='ANTHROPIC_API_KEY',
    min_length=20
)

# Model name
validate_model_name(
    model,
    allowed_models=['claude-sonnet-4-5-20250929'],
    field='model'
)

# Max tokens
validate_max_tokens(max_tokens)
```

### User Input Validation

```python
from src.utils.validators import (
    validate_user_query,
    sanitize_user_input
)

# Validate user query
validate_user_query(
    query,
    min_length=1,
    max_length=10000
)

# Sanitize input (remove control characters, etc.)
safe_input = sanitize_user_input(user_input)
```

### Composite Validation

```python
from src.utils.validators import (
    validate_agent_config,
    validate_code_generation_params
)

# Validate agent configuration
validate_agent_config(
    api_key=api_key,
    model='claude-sonnet-4-5-20250929',
    max_tokens=4096,
    max_iterations=10
)

# Validate code generation parameters
validate_code_generation_params(
    api_name='Twilio',
    use_case='send SMS'
)
```

---

## Error Handling Patterns

### Pattern 1: Try-Except with Structured Response

```python
def process_request(user_input):
    """Process request with comprehensive error handling."""
    try:
        # Validate input
        validate_user_query(user_input)

        # Process
        result = do_processing(user_input)

        return {
            'success': True,
            'data': result
        }

    except ValidationError as e:
        logger.error(f"Validation error: {e}")
        return {
            'success': False,
            'error': e.message,
            'error_code': e.error_code,
            'suggestion': e.suggestion
        }

    except ToolError as e:
        logger.error(f"Tool error: {e}")
        return {
            'success': False,
            'error': e.message,
            'suggestion': e.suggestion
        }

    except APIError as e:
        logger.error(f"API error: {e}")
        return {
            'success': False,
            'error': 'Service temporarily unavailable',
            'suggestion': e.suggestion
        }

    except Exception as e:
        logger.exception(f"Unexpected error: {e}")
        return {
            'success': False,
            'error': 'An unexpected error occurred',
            'suggestion': 'Please try again'
        }
```

### Pattern 2: Validation at Entry Points

```python
def create_agent(api_key, model, max_tokens, max_iterations):
    """Create agent with input validation."""
    # Validate ALL inputs at entry point
    validate_agent_config(
        api_key=api_key,
        model=model,
        max_tokens=max_tokens,
        max_iterations=max_iterations
    )

    # Now safe to proceed
    return ClaudeAPIAgent(
        api_key=api_key,
        model=model,
        max_tokens=max_tokens,
        max_iterations=max_iterations
    )
```

### Pattern 3: Retry with Fallback

```python
from src.utils.retry import retry_api_call
from src.utils.exceptions import is_transient_error

def fetch_documentation(api_name):
    """Fetch documentation with retry and fallback."""
    try:
        # Try with retry
        return retry_api_call(
            lambda: fetch_from_official_source(api_name),
            api_name=f"{api_name} documentation"
        )

    except Exception as e:
        if is_transient_error(e):
            # Transient error after retries - use fallback
            logger.warning(f"Failed to fetch docs after retries: {e}. Using fallback.")
            return get_fallback_documentation(api_name)
        else:
            # Permanent error - re-raise
            raise
```

### Pattern 4: Context Manager for Resource Cleanup

```python
from contextlib import contextmanager

@contextmanager
def agent_session(api_key):
    """Manage agent session with automatic cleanup."""
    agent = None
    try:
        # Setup
        validate_api_key(api_key)
        agent = ClaudeAPIAgent(api_key=api_key)

        yield agent

    except Exception as e:
        logger.error(f"Session error: {e}")
        raise

    finally:
        # Cleanup
        if agent:
            agent.clear_history()

# Usage
with agent_session(api_key) as agent:
    response = agent.process_request("...")
```

### Pattern 5: Error Recovery

```python
def resilient_tool_execution(tool_name, tool_input):
    """Execute tool with error recovery."""
    try:
        # Try primary tool
        return execute_tool(tool_name, tool_input)

    except ToolError as e:
        logger.warning(f"Tool {tool_name} failed: {e}")

        # Try fallback strategy
        if tool_name == 'doc_fetcher':
            # Fallback: use cached docs
            logger.info("Using cached documentation as fallback")
            return get_cached_docs(tool_input.get('api_name'))
        elif tool_name == 'pattern_matcher':
            # Fallback: ask user to clarify
            raise ValidationError(
                "Could not determine which API you need",
                suggestion="Please specify the API name (e.g., 'Use Twilio')"
            )
        else:
            # No fallback available
            raise
```

---

## Integration Examples

### Example 1: Update claude_agent.py

```python
from src.utils.exceptions import (
    ValidationError,
    APIError,
    MaxIterationsError
)
from src.utils.validators import validate_agent_config
from src.utils.retry import retry_api_call

class ClaudeAPIAgent:
    def __init__(self, api_key, model, max_tokens, max_iterations):
        # Validate configuration
        validate_agent_config(
            api_key=api_key,
            model=model,
            max_tokens=max_tokens,
            max_iterations=max_iterations
        )

        # ... initialization ...

    def process_request(self, user_request):
        # Validate input
        validate_user_query(user_request)

        for iteration in range(self.max_iterations):
            try:
                # Call Claude API with retry
                response = retry_api_call(
                    lambda: self.client.messages.create(...),
                    api_name="Claude API"
                )

                # ... process response ...

            except APIError as e:
                logger.error(f"API error: {e}")
                return f"I encountered an error: {e.message}. {e.suggestion}"

        # Hit max iterations
        raise MaxIterationsError(
            max_iterations=self.max_iterations
        )
```

### Example 2: Update pattern_matcher.py

```python
from src.utils.exceptions import PatternMatcherError
from src.utils.validators import validate_user_query

def match_use_case_to_api(user_query):
    """Match user query to API with validation."""
    try:
        # Validate input
        validate_user_query(user_query, max_length=1000)

        # Extract keywords
        keywords = extract_keywords(user_query)

        if not keywords:
            raise PatternMatcherError(
                "Could not extract meaningful keywords from query",
                suggestion="Try being more specific about what you want to do"
            )

        # ... matching logic ...

        if not matches:
            raise PatternMatcherError(
                "No matching APIs found for your request",
                suggestion="Try describing your use case differently, or specify an API name"
            )

        return {
            'success': True,
            'matches': matches
        }

    except ValidationError as e:
        return {'success': False, 'error': e.message, 'suggestion': e.suggestion}
    except PatternMatcherError as e:
        return {'success': False, 'error': e.message, 'suggestion': e.suggestion}
    except Exception as e:
        logger.exception(f"Unexpected error: {e}")
        return {'success': False, 'error': 'Pattern matching failed'}
```

### Example 3: Update CLI error display

```python
from src.utils.exceptions import get_user_friendly_message

class InteractiveCLI:
    def _handle_request(self, user_request):
        try:
            response = self.agent.process_request(user_request)
            self._display_response(response)

        except ValidationError as e:
            self._print_error(
                "Invalid Input",
                e.message,
                e.suggestion
            )

        except AgentException as e:
            self._print_error(
                "Agent Error",
                e.message,
                e.suggestion
            )

        except Exception as e:
            # Catch-all for unexpected errors
            friendly_msg = get_user_friendly_message(e)
            self._print_error(
                "Unexpected Error",
                friendly_msg,
                "Please try again or rephrase your request"
            )
```

---

## Best Practices

### 1. Validate Early

```python
# ✅ GOOD: Validate at entry point
def process_request(user_input):
    validate_user_query(user_input)  # Validate first
    # Now safe to process
    return do_processing(user_input)

# ❌ BAD: Validate too late
def process_request(user_input):
    result = do_processing(user_input)  # May crash with invalid input
    validate_user_query(user_input)  # Too late
    return result
```

### 2. Use Specific Exceptions

```python
# ✅ GOOD: Specific exception types
try:
    call_api()
except AuthenticationError:
    # Handle auth failure
except RateLimitError:
    # Handle rate limit
except APIError:
    # Handle other API errors

# ❌ BAD: Catch everything
try:
    call_api()
except Exception:
    # Too broad - can't handle different errors appropriately
```

### 3. Provide Helpful Error Messages

```python
# ✅ GOOD: Clear message + suggestion
raise ValidationError(
    "Email must include '@' symbol",
    field='email',
    value=email,
    suggestion="Use format: user@example.com"
)

# ❌ BAD: Vague message
raise ValueError("Invalid email")
```

### 4. Log Errors Properly

```python
# ✅ GOOD: Log with context
try:
    result = process_data(data)
except Exception as e:
    logger.exception(f"Failed to process data for user {user_id}: {e}")
    raise

# ❌ BAD: Silent failure
try:
    result = process_data(data)
except:
    pass  # Error is swallowed - hard to debug
```

### 5. Don't Expose Sensitive Information

```python
# ✅ GOOD: Sanitized error message
except Exception as e:
    return {
        'error': 'Authentication failed',
        'suggestion': 'Check your API key'
    }

# ❌ BAD: Exposes API key
except Exception as e:
    return {
        'error': f'Failed with key: {api_key}'  # Leaks secret!
    }
```

### 6. Use Retry for Transient Errors Only

```python
# ✅ GOOD: Selective retry
@retry_with_backoff(
    retry_on=(TimeoutError, ConnectionError, RateLimitError)
)
def fetch_data():
    return requests.get(url)

# ❌ BAD: Retry everything (including permanent errors)
@retry_with_backoff(
    retry_on=(Exception,)  # Will retry auth failures, validation errors, etc.
)
def fetch_data():
    return requests.get(url)
```

### 7. Handle Errors at the Right Level

```python
# ✅ GOOD: Handle at appropriate level
def low_level_function():
    # Low-level function: let errors propagate
    return risky_operation()

def high_level_api():
    try:
        # High-level API: catch and handle
        return low_level_function()
    except Exception as e:
        return {'success': False, 'error': str(e)}

# ❌ BAD: Handle too early
def low_level_function():
    try:
        return risky_operation()
    except:
        return None  # Caller can't distinguish success from failure
```

### 8. Clean Up Resources

```python
# ✅ GOOD: Use try-finally or context manager
file = None
try:
    file = open('data.txt')
    process_file(file)
finally:
    if file:
        file.close()

# Better: use context manager
with open('data.txt') as file:
    process_file(file)

# ❌ BAD: No cleanup
file = open('data.txt')
process_file(file)
# File never closed if error occurs
```

### 9. Return Structured Errors

```python
# ✅ GOOD: Structured error response
return {
    'success': False,
    'error': 'Validation failed',
    'error_code': 'VALIDATION_ERROR',
    'field': 'email',
    'suggestion': 'Use format: user@example.com'
}

# ❌ BAD: Inconsistent error responses
return "Error: validation failed"  # String
return None  # None
return False  # Boolean
```

### 10. Test Error Paths

```python
# ✅ GOOD: Test both success and failure
def test_pattern_matcher():
    # Test success
    result = match_use_case_to_api("send SMS")
    assert result['success'] is True

    # Test failure
    result = match_use_case_to_api("")
    assert result['success'] is False
    assert 'error' in result

# ❌ BAD: Only test happy path
def test_pattern_matcher():
    result = match_use_case_to_api("send SMS")
    assert result['success'] is True
    # What happens with invalid input?
```

---

## Summary

**Error Handling Checklist:**

- [ ] Use custom exceptions for different error types
- [ ] Validate inputs at entry points
- [ ] Retry transient errors with exponential backoff
- [ ] Provide clear, actionable error messages
- [ ] Include suggestions for fixing errors
- [ ] Log errors with context
- [ ] Don't expose sensitive information
- [ ] Handle errors at appropriate levels
- [ ] Clean up resources properly
- [ ] Return structured error responses
- [ ] Test both success and failure paths

**Key Takeaway:**

Good error handling makes your system:
- **Robust**: Handles failures gracefully
- **User-friendly**: Clear messages and suggestions
- **Debuggable**: Detailed logs for troubleshooting
- **Secure**: Doesn't leak sensitive information
- **Reliable**: Retries transient failures automatically
