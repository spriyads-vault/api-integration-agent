"""
Integration Tests Package

This package contains integration tests that verify the complete system
works correctly with real data and realistic scenarios.

Test Categories:
- test_tool_integration.py: Tool functionality with real data
- test_agent_workflow.py: Agent ReAct loop and decision making
- test_cli_integration.py: CLI functionality and user interaction

Run all integration tests:
    pytest tests/integration/ -v

Run specific test file:
    pytest tests/integration/test_tool_integration.py -v

Run with coverage:
    pytest tests/integration/ --cov=src --cov-report=html
"""
