"""
Pytest Configuration and Shared Fixtures

This file provides:
- Pytest configuration
- Shared fixtures used across tests
- Test utilities and helpers
- Mock data and responses

Fixtures are reusable test components that pytest automatically provides to tests.
They handle setup/teardown and reduce code duplication.

Example:
    def test_agent(agent_instance):
        # agent_instance is a fixture - pytest provides it automatically
        response = agent_instance.process_request("test")
        assert response is not None
"""

import sys
import os
import pytest
import json
from pathlib import Path
from typing import Dict, Any, List
from unittest.mock import Mock, MagicMock

# Add project root to path
project_root = Path(__file__).parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))


# ============================================================================
# Pytest Configuration
# ============================================================================

def pytest_configure(config):
    """
    Pytest hook called before test collection.

    Registers custom markers for categorizing tests.
    """
    # Register markers
    config.addinivalue_line(
        "markers",
        "integration: marks tests as integration tests (deselect with '-m \"not integration\"')"
    )
    config.addinivalue_line(
        "markers",
        "slow: marks tests as slow (deselect with '-m \"not slow\"')"
    )
    config.addinivalue_line(
        "markers",
        "requires_api: marks tests that require API keys"
    )


# ============================================================================
# Path Fixtures
# ============================================================================

@pytest.fixture(scope="session")
def project_root_path():
    """
    Provide the project root path.

    Scope='session' means this is computed once per test session.
    """
    return Path(__file__).parent.parent


@pytest.fixture(scope="session")
def knowledge_path(project_root_path):
    """Provide path to knowledge directory."""
    return project_root_path / "knowledge"


@pytest.fixture(scope="session")
def templates_path(project_root_path):
    """Provide path to templates directory."""
    return project_root_path / "templates"


# ============================================================================
# Knowledge Base Fixtures
# ============================================================================

@pytest.fixture(scope="session")
def api_registry(knowledge_path):
    """
    Load the API registry JSON.

    Returns the full registry data structure.
    Scope='session' means we load it once and reuse.
    """
    registry_file = knowledge_path / "api_registry.json"
    with open(registry_file, 'r') as f:
        return json.load(f)


@pytest.fixture(scope="session")
def patterns_data(knowledge_path):
    """Load the patterns JSON."""
    patterns_file = knowledge_path / "patterns.json"
    with open(patterns_file, 'r') as f:
        return json.load(f)


@pytest.fixture
def sample_api_config(api_registry):
    """
    Provide a sample API configuration (Twilio).

    Useful for tests that need API metadata without caring which API.
    """
    # Find Twilio in the registry
    for api in api_registry['apis']:
        if api['id'] == 'twilio':
            return api

    # Fallback: return first API
    return api_registry['apis'][0]


# ============================================================================
# Tool Fixtures
# ============================================================================

@pytest.fixture
def pattern_matcher():
    """
    Provide the pattern_matcher function.

    This is a function fixture - returns the actual function to test.
    """
    from src.tools.pattern_matcher import match_use_case_to_api
    return match_use_case_to_api


@pytest.fixture
def doc_fetcher():
    """Provide the doc_fetcher function."""
    from src.tools.doc_fetcher import fetch_api_docs
    return fetch_api_docs


@pytest.fixture
def code_generator():
    """Provide a PythonCodeGenerator instance."""
    from src.generators.python_generator import PythonCodeGenerator
    return PythonCodeGenerator()


# ============================================================================
# Agent Fixtures
# ============================================================================

@pytest.fixture
def base_agent():
    """
    Provide the base (rule-based) agent from Step 6.

    This agent doesn't require API keys, so it's useful for testing
    the ReAct loop structure without incurring API costs.
    """
    from src.agent.core import APIIntegrationAgent
    return APIIntegrationAgent()


@pytest.fixture
def mock_claude_client():
    """
    Provide a mock Claude API client.

    This allows testing ClaudeAPIAgent without making real API calls.
    Tests can configure the mock to return specific responses.

    Example:
        def test_agent(mock_claude_client):
            mock_claude_client.messages.create.return_value = Mock(
                stop_reason="end_turn",
                content=[Mock(type="text", text="Response")]
            )
    """
    mock = MagicMock()

    # Configure default response
    mock.messages.create.return_value = Mock(
        stop_reason="end_turn",
        content=[Mock(type="text", text="Test response")]
    )

    return mock


@pytest.fixture
def claude_agent_with_mock(mock_claude_client, monkeypatch):
    """
    Provide a ClaudeAPIAgent with mocked API client.

    This fixture:
    1. Creates a ClaudeAPIAgent
    2. Replaces its client with our mock
    3. Returns the agent for testing

    The agent behaves normally but doesn't make real API calls.
    """
    # Set a dummy API key for initialization
    monkeypatch.setenv('ANTHROPIC_API_KEY', 'sk-ant-test-key-12345')

    from src.agent.claude_agent import ClaudeAPIAgent

    # Create agent
    agent = ClaudeAPIAgent()

    # Replace client with mock
    agent.client = mock_claude_client

    return agent


# ============================================================================
# Test Data Fixtures
# ============================================================================

@pytest.fixture
def sample_queries():
    """
    Provide sample user queries for testing.

    Returns a dict mapping query types to example queries.
    """
    return {
        'sms': [
            "I want to send SMS messages",
            "Need to send text messages to users",
            "How do I send SMS?",
        ],
        'payment': [
            "I need to accept credit card payments",
            "How do I process payments?",
            "Accept credit cards with Stripe",
        ],
        'email': [
            "Send emails to customers",
            "I want to send transactional emails",
            "Email integration needed",
        ],
        'slack': [
            "Post messages to Slack",
            "Send Slack notifications",
            "Integrate with Slack",
        ],
        'github': [
            "Create GitHub issues",
            "I want to interact with GitHub API",
            "Automate GitHub workflows",
        ],
        'ambiguous': [
            "I need API integration",  # Too vague
            "Help me",  # No clear intent
            "What can you do?",  # Question, not request
        ]
    }


@pytest.fixture
def expected_api_matches():
    """
    Expected API matches for sample queries.

    Maps query types to expected API IDs.
    Useful for validation in tests.
    """
    return {
        'sms': 'twilio',
        'payment': 'stripe',
        'email': 'sendgrid',
        'slack': 'slack',
        'github': 'github',
    }


# ============================================================================
# Mock Response Fixtures
# ============================================================================

@pytest.fixture
def mock_claude_tool_use_response():
    """
    Mock Claude response that requests a tool use.

    Simulates Claude deciding to use pattern_matcher tool.
    """
    tool_use_block = Mock()
    tool_use_block.type = "tool_use"
    tool_use_block.id = "toolu_test123"
    tool_use_block.name = "pattern_matcher"
    tool_use_block.input = {"user_query": "I want to send SMS"}

    text_block = Mock()
    text_block.type = "text"
    text_block.text = "Let me find the right API for you."

    response = Mock()
    response.stop_reason = "tool_use"
    response.content = [text_block, tool_use_block]

    return response


@pytest.fixture
def mock_claude_end_turn_response():
    """
    Mock Claude response that finishes (end_turn).

    Simulates Claude providing a final answer.
    """
    text_block = Mock()
    text_block.type = "text"
    text_block.text = "I recommend using Twilio for SMS messaging. Here's the code..."

    response = Mock()
    response.stop_reason = "end_turn"
    response.content = [text_block]

    return response


@pytest.fixture
def mock_pattern_matcher_result():
    """Mock result from pattern_matcher tool."""
    return {
        'success': True,
        'matches': [
            {
                'api_id': 'twilio',
                'api_name': 'Twilio',
                'score': 0.95,
                'confidence': 'high',
                'matched_keywords': ['sms', 'send', 'message'],
                'use_cases': ['send SMS messages', 'voice calls']
            }
        ],
        'query_keywords': ['send', 'sms', 'message'],
        'total_matches': 1
    }


@pytest.fixture
def mock_doc_fetcher_result():
    """Mock result from doc_fetcher tool."""
    return {
        'success': True,
        'data': {
            'api_name': 'Twilio',
            'title': 'Twilio SMS API Documentation',
            'url': 'https://www.twilio.com/docs/sms',
            'sections': [
                {
                    'title': 'Send an SMS',
                    'content': 'To send an SMS message, make a POST request...',
                    'code_examples': [
                        {
                            'language': 'python',
                            'code': 'from twilio.rest import Client\nclient = Client(...)'
                        }
                    ]
                }
            ],
            'fetched_at': '2024-01-01T00:00:00'
        },
        'error': None
    }


@pytest.fixture
def mock_code_generator_result():
    """Mock result from code_generator tool."""
    return {
        'success': True,
        'code': '''import os
import logging
from typing import Dict, Any, Optional
from twilio.rest import Client

def send_sms(to: str, message: str) -> Dict[str, Any]:
    """Send SMS message using Twilio."""
    client = Client(
        os.getenv("TWILIO_ACCOUNT_SID"),
        os.getenv("TWILIO_AUTH_TOKEN")
    )

    result = client.messages.create(
        to=to,
        from_=os.getenv("TWILIO_PHONE_NUMBER"),
        body=message
    )

    return {"success": True, "message_sid": result.sid}
''',
        'filename': 'twilio_send_sms.py',
        'api_name': 'Twilio',
        'use_case': 'send SMS'
    }


# ============================================================================
# Utility Fixtures
# ============================================================================

@pytest.fixture
def temp_env_vars(monkeypatch):
    """
    Provide a fixture to safely set temporary environment variables.

    Example:
        def test_api_key(temp_env_vars):
            temp_env_vars('ANTHROPIC_API_KEY', 'test-key')
            # Test code that uses the env var
            # After test, env var is automatically cleaned up
    """
    def _set_env(key: str, value: str):
        monkeypatch.setenv(key, value)

    return _set_env


@pytest.fixture
def capture_logs(caplog):
    """
    Provide enhanced log capturing.

    Example:
        def test_logging(capture_logs):
            with capture_logs('INFO'):
                some_function()  # Logs at INFO level

            assert "Expected log message" in capture_logs.text
    """
    import logging
    caplog.set_level(logging.DEBUG)
    return caplog


# ============================================================================
# Cleanup Fixtures
# ============================================================================

@pytest.fixture(autouse=True)
def reset_agent_state():
    """
    Automatically reset agent state between tests.

    autouse=True means this runs for every test automatically.
    Ensures tests don't interfere with each other.
    """
    # Setup: nothing needed
    yield  # Test runs here

    # Teardown: could clear any global state if needed
    pass


# ============================================================================
# Helper Functions
# ============================================================================

def create_mock_api_response(content: str, stop_reason: str = "end_turn"):
    """
    Helper to create a mock Claude API response.

    Args:
        content: Text content of the response
        stop_reason: Why Claude stopped (end_turn, tool_use, etc.)

    Returns:
        Mock response object
    """
    text_block = Mock()
    text_block.type = "text"
    text_block.text = content

    response = Mock()
    response.stop_reason = stop_reason
    response.content = [text_block]

    return response


def assert_valid_python_code(code: str):
    """
    Helper to validate that a string is valid Python code.

    Args:
        code: Python code string

    Raises:
        AssertionError: If code is not valid Python
    """
    import ast
    try:
        ast.parse(code)
    except SyntaxError as e:
        raise AssertionError(f"Invalid Python code: {e}")


# Export helpers for use in tests
__all__ = [
    'create_mock_api_response',
    'assert_valid_python_code',
]
