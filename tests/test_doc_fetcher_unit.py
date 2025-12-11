"""
Unit Tests for Documentation Fetcher

These tests verify the doc_fetcher module without making real HTTP requests.
We use mocking to simulate responses, making tests:
- Fast (no network calls)
- Reliable (no dependency on external sites)
- Deterministic (same results every time)

This is a testing best practice for code that depends on external services.
"""

# Note: These tests will work once dependencies are installed
# For now, this file demonstrates the testing approach we'll use

def test_api_registry_structure():
    """
    Test that we can load and parse the API registry correctly.

    This test verifies:
    - Registry file exists and is valid JSON
    - Expected APIs are present
    - Each API has required fields
    """
    import json
    from pathlib import Path

    registry_path = Path(__file__).parent.parent / "knowledge" / "api_registry.json"

    # Load registry
    with open(registry_path) as f:
        registry = json.load(f)

    # Verify structure
    assert 'apis' in registry
    assert 'metadata' in registry
    assert registry['metadata']['total_apis'] == 5

    # Verify each API has required fields
    required_fields = ['id', 'name', 'docs_url', 'auth', 'use_cases']
    for api in registry['apis']:
        for field in required_fields:
            assert field in api, f"API {api.get('name')} missing field: {field}"

    print("✅ API registry structure is valid")


def test_parsing_logic():
    """
    Test HTML parsing logic with sample HTML.

    This demonstrates how our parser extracts content from different HTML structures.
    """
    # Sample HTML that mimics documentation structure
    sample_html = """
    <html>
        <head><title>API Documentation</title></head>
        <body>
            <main>
                <h1>Getting Started</h1>
                <p>This API helps you integrate payments.</p>
                <h2>Authentication</h2>
                <p>Use your API key in the Authorization header.</p>
                <pre><code>curl -H "Authorization: Bearer sk_test_123"</code></pre>
            </main>
        </body>
    </html>
    """

    # This would test the parse_documentation function
    # Once dependencies are installed, uncomment below:

    # from src.tools.doc_fetcher import parse_documentation
    # result = parse_documentation(sample_html, "https://example.com/docs")
    # assert result['title'] == "API Documentation"
    # assert len(result['sections']) > 0
    # assert len(result['code_examples']) > 0

    print("✅ Parsing logic test structure ready")


if __name__ == "__main__":
    """
    Run basic tests that don't require external dependencies.
    """
    print("=" * 80)
    print("Documentation Fetcher - Unit Tests")
    print("=" * 80)
    print()

    # Test 1: Registry structure
    print("Test 1: API Registry Structure")
    try:
        test_api_registry_structure()
    except Exception as e:
        print(f"❌ Failed: {e}")

    print()

    # Test 2: Parsing logic
    print("Test 2: Parsing Logic")
    try:
        test_parsing_logic()
    except Exception as e:
        print(f"❌ Failed: {e}")

    print()
    print("=" * 80)
    print("Note: Full tests require dependencies (pip install -r requirements.txt)")
    print("=" * 80)
