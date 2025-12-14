#!/usr/bin/env python3
"""
Error Handling Demo

This example demonstrates how the agent handles various error scenarios gracefully.

What this example shows:
- Invalid API key handling
- Network error scenarios
- Validation errors
- Tool failures
- How to handle errors in your code

Run:
    python examples/error_handling_demo.py
"""

import os
import sys
from pathlib import Path

project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.agent.claude_agent import ClaudeAPIAgent, ClaudeAgentError
from src.utils.exceptions import ValidationError, APIError
from src.utils.validators import validate_user_query, validate_api_key


def demo_validation_errors():
    """Demonstrate input validation errors."""
    print("\n" + "=" * 70)
    print("Demo 1: Input Validation Errors")
    print("=" * 70)
    print()

    # Example 1: Empty query
    print("1. Empty query:")
    try:
        validate_user_query("")
    except ValidationError as e:
        print(f"   ❌ Error: {e.message}")
        print(f"   💡 Suggestion: {e.suggestion}")

    # Example 2: Query too long
    print("\n2. Query too long:")
    long_query = "send SMS " * 2000  # Very long query
    try:
        validate_user_query(long_query, max_length=1000)
    except ValidationError as e:
        print(f"   ❌ Error: {e.message}")
        print(f"   💡 Suggestion: {e.suggestion}")

    # Example 3: Invalid API key
    print("\n3. Invalid API key:")
    try:
        validate_api_key("invalid", key_name="ANTHROPIC_API_KEY")
    except ValidationError as e:
        print(f"   ❌ Error: {e.message}")
        print(f"   💡 Suggestion: {e.suggestion}")

    print("\n✅ Validation catches problems early before they cause crashes!")


def demo_api_initialization_errors():
    """Demonstrate API initialization errors."""
    print("\n" + "=" * 70)
    print("Demo 2: API Initialization Errors")
    print("=" * 70)
    print()

    # Save original API key
    original_key = os.environ.get('ANTHROPIC_API_KEY')

    # Example 1: Missing API key
    print("1. Missing API key:")
    try:
        # Temporarily remove API key
        if 'ANTHROPIC_API_KEY' in os.environ:
            del os.environ['ANTHROPIC_API_KEY']

        agent = ClaudeAPIAgent()
    except ValueError as e:
        print(f"   ❌ Error: {e}")
        print("   💡 Clear error message tells user what's wrong")

    # Restore API key
    if original_key:
        os.environ['ANTHROPIC_API_KEY'] = original_key

    # Example 2: Invalid API key (placeholder)
    print("\n2. Placeholder API key:")
    try:
        agent = ClaudeAPIAgent(api_key="your-api-key-here")
    except Exception as e:
        print(f"   ❌ Error: {e}")
        print("   💡 Agent detects placeholder values")

    print("\n✅ Initialization errors are caught before API calls!")


def demo_graceful_degradation():
    """Demonstrate graceful degradation when services fail."""
    print("\n" + "=" * 70)
    print("Demo 3: Graceful Degradation")
    print("=" * 70)
    print()

    # Check if API key is available
    if not os.getenv('ANTHROPIC_API_KEY'):
        print("⚠️  No API key set - skipping this demo")
        print("   (This demo requires a valid API key)")
        return

    print("When the Claude API is unavailable:")
    print()
    print("1. The agent detects the error")
    print("2. Returns a user-friendly error message")
    print("3. Suggests next steps")
    print("4. Logs the error for debugging")
    print()
    print("Example error response:")
    print({
        'success': False,
        'error': 'Service temporarily unavailable',
        'error_code': 'API_ERROR',
        'suggestion': 'Please try again in a few moments'
    })

    print("\n✅ No crashes - users get helpful error messages!")


def demo_error_response_structure():
    """Demonstrate structured error responses."""
    print("\n" + "=" * 70)
    print("Demo 4: Structured Error Responses")
    print("=" * 70)
    print()

    print("All errors return a consistent structure:")
    print()

    # Show example error structures
    examples = [
        {
            'name': 'Validation Error',
            'response': {
                'success': False,
                'error': 'Query cannot be empty',
                'error_code': 'VALIDATION_ERROR',
                'field': 'query',
                'suggestion': 'Please provide a non-empty query'
            }
        },
        {
            'name': 'API Error',
            'response': {
                'success': False,
                'error': 'Invalid API key',
                'error_code': 'AUTHENTICATION_ERROR',
                'suggestion': 'Check your ANTHROPIC_API_KEY environment variable'
            }
        },
        {
            'name': 'Tool Error',
            'response': {
                'success': False,
                'error': 'Failed to fetch documentation',
                'error_code': 'DOC_FETCHER_ERROR',
                'tool_name': 'doc_fetcher',
                'suggestion': 'Check your internet connection'
            }
        }
    ]

    for example in examples:
        print(f"{example['name']}:")
        print(f"  {example['response']}")
        print()

    print("Benefits of structured errors:")
    print("  ✅ Consistent format across all errors")
    print("  ✅ Machine-readable error codes")
    print("  ✅ Human-readable messages")
    print("  ✅ Actionable suggestions")
    print("  ✅ Additional context (field names, etc.)")


def demo_error_handling_best_practices():
    """Show best practices for error handling."""
    print("\n" + "=" * 70)
    print("Demo 5: Error Handling Best Practices")
    print("=" * 70)
    print()

    print("When using the agent in your code:\n")

    print("✅ GOOD: Catch specific exceptions")
    print("""
    try:
        response = agent.process_request(query)
    except ValidationError as e:
        # Handle validation errors specifically
        show_user_error(e.message, e.suggestion)
    except APIError as e:
        # Handle API errors
        log_error(e)
        show_user("Service unavailable. Try again later.")
    except Exception as e:
        # Catch-all for unexpected errors
        log_exception(e)
        show_user("An unexpected error occurred")
    """)

    print("\n❌ BAD: Catch everything blindly")
    print("""
    try:
        response = agent.process_request(query)
    except:
        pass  # Silent failure - hard to debug!
    """)

    print("\n✅ GOOD: Validate inputs early")
    print("""
    from src.utils.validators import validate_user_query

    # Validate BEFORE calling agent
    validate_user_query(user_input, max_length=1000)
    response = agent.process_request(user_input)
    """)

    print("\n❌ BAD: Let agent handle invalid input")
    print("""
    # No validation
    response = agent.process_request(potentially_invalid_input)
    # May fail deep in the processing
    """)

    print("\n✅ GOOD: Use structured error responses")
    print("""
    def process_request(query):
        try:
            result = agent.process_request(query)
            return {'success': True, 'data': result}
        except AgentException as e:
            return e.to_dict()  # Structured error
    """)


def main():
    """Run error handling demo."""

    print("=" * 70)
    print("API Integration Agent - Error Handling Demo")
    print("=" * 70)
    print()
    print("This demo shows how the agent handles errors gracefully.")
    print()

    # Run demos
    demo_validation_errors()
    demo_api_initialization_errors()
    demo_graceful_degradation()
    demo_error_response_structure()
    demo_error_handling_best_practices()

    # Summary
    print("\n" + "=" * 70)
    print("Summary")
    print("=" * 70)
    print()
    print("The agent provides robust error handling:")
    print()
    print("✅ Input Validation")
    print("   - Catches invalid inputs early")
    print("   - Provides clear error messages")
    print("   - Suggests fixes")
    print()
    print("✅ API Error Handling")
    print("   - Graceful degradation")
    print("   - User-friendly messages")
    print("   - Automatic retries for transient errors")
    print()
    print("✅ Structured Responses")
    print("   - Consistent error format")
    print("   - Machine-readable codes")
    print("   - Actionable suggestions")
    print()
    print("✅ Best Practices")
    print("   - Validate early")
    print("   - Catch specific exceptions")
    print("   - Log for debugging")
    print("   - Never expose sensitive data")
    print()
    print("See src/utils/ERROR_HANDLING_GUIDE.md for complete guide!")


if __name__ == "__main__":
    main()
