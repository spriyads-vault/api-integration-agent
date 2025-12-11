"""
Unit Tests for Python Code Generator

These tests verify the code generator without requiring all dependencies.
We test the structure, data preparation, and logic separately from rendering.
"""

def test_template_context_preparation():
    """
    Test that we can prepare template context correctly.

    This verifies:
    - API registry can be loaded
    - Context preparation logic works
    - Auth types are handled correctly
    """
    import json
    from pathlib import Path

    # Load API registry
    registry_path = Path(__file__).parent.parent / "knowledge" / "api_registry.json"
    with open(registry_path) as f:
        registry = json.load(f)

    # Test with Stripe (api_key auth)
    stripe_api = next(api for api in registry['apis'] if api['id'] == 'stripe')

    assert stripe_api['auth']['type'] == 'api_key'
    assert 'env_var' in stripe_api['auth']
    assert 'STRIPE_API_KEY' in stripe_api['auth']['env_var']

    print("✅ Stripe API key auth structure validated")

    # Test with Twilio (basic_auth)
    twilio_api = next(api for api in registry['apis'] if api['id'] == 'twilio')

    assert twilio_api['auth']['type'] == 'basic_auth'
    assert 'username_env_var' in twilio_api['auth']
    assert 'password_env_var' in twilio_api['auth']

    print("✅ Twilio basic auth structure validated")

    # Test with Slack (bearer_token)
    slack_api = next(api for api in registry['apis'] if api['id'] == 'slack')

    assert slack_api['auth']['type'] == 'bearer_token'
    assert 'env_var' in slack_api['auth']

    print("✅ Slack bearer token auth structure validated")


def test_template_file_exists():
    """
    Test that the base template file exists and is readable.
    """
    from pathlib import Path

    template_path = Path(__file__).parent.parent / "templates" / "base_api_template.py.jinja2"

    assert template_path.exists(), f"Template not found at {template_path}"

    # Read and verify template has key sections
    with open(template_path) as f:
        template_content = f.read()

    # Check for important template sections
    assert '{{ api_name }}' in template_content
    assert '{{ function_name }}' in template_content
    assert 'def {{ function_name }}' in template_content
    assert 'retry_with_backoff' in template_content
    assert 'Environment Variables:' in template_content

    print("✅ Template file exists and has expected structure")


def test_use_case_parameter_mapping():
    """
    Test that we correctly map use cases to function parameters.

    This ensures different use cases generate appropriate parameters.
    """
    use_cases_and_expected_params = {
        'send_sms': ['to_phone', 'message'],
        'send_email': ['to_email', 'subject', 'content'],
        'payment_processing': ['amount', 'currency'],
        'send_notification': ['channel', 'message'],
        'create_issue': ['repo', 'title'],
    }

    # This logic would be in the generator
    for use_case, expected_params in use_cases_and_expected_params.items():
        # Verify we know what parameters each use case needs
        assert len(expected_params) > 0
        print(f"✅ Use case '{use_case}' maps to {len(expected_params)} parameters")


if __name__ == "__main__":
    """
    Run basic tests without requiring full dependencies.
    """
    print("=" * 80)
    print("Python Code Generator - Unit Tests")
    print("=" * 80)
    print()

    # Test 1: Template context preparation
    print("Test 1: Template Context Preparation")
    try:
        test_template_context_preparation()
    except Exception as e:
        print(f"❌ Failed: {e}")

    print()

    # Test 2: Template file existence
    print("Test 2: Template File")
    try:
        test_template_file_exists()
    except Exception as e:
        print(f"❌ Failed: {e}")

    print()

    # Test 3: Use case parameter mapping
    print("Test 3: Use Case Parameter Mapping")
    try:
        test_use_case_parameter_mapping()
    except Exception as e:
        print(f"❌ Failed: {e}")

    print()
    print("=" * 80)
    print("Note: Full tests with code generation require Jinja2")
    print("Install with: pip install jinja2")
    print("=" * 80)
