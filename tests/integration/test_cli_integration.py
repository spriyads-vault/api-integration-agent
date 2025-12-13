"""
CLI Integration Tests

Tests that verify the interactive CLI works correctly.

These tests:
- Test command parsing
- Verify response formatting
- Check session management
- Test error display
- Validate user interaction flow

Note: These tests mock user input and verify CLI behavior
without requiring manual interaction.

Run with:
    pytest tests/integration/test_cli_integration.py -v
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from io import StringIO


# ============================================================================
# CLI Initialization Tests
# ============================================================================

class TestCLIInitialization:
    """
    Test CLI initialization and setup.
    """

    @pytest.mark.integration
    def test_cli_initializes_with_api_key(self, monkeypatch):
        """Test that CLI initializes successfully with API key."""
        # Set API key
        monkeypatch.setenv('ANTHROPIC_API_KEY', 'sk-ant-test-key')

        from src.cli.cli import InteractiveCLI

        # Should initialize without error
        cli = InteractiveCLI()

        assert cli is not None
        assert cli.agent is not None
        assert cli.running is False  # Not running until run() is called

    @pytest.mark.integration
    def test_cli_initialization_fails_without_api_key(self, monkeypatch):
        """Test that CLI initialization fails gracefully without API key."""
        # Remove API key if set
        monkeypatch.delenv('ANTHROPIC_API_KEY', raising=False)

        from src.cli.cli import InteractiveCLI

        # Should raise ValueError
        with pytest.raises(ValueError, match="API key"):
            InteractiveCLI()


# ============================================================================
# Command Parsing Tests
# ============================================================================

class TestCLICommandParsing:
    """
    Test that CLI correctly parses and handles commands.
    """

    @pytest.fixture
    def cli_instance(self, monkeypatch):
        """Provide a CLI instance for testing."""
        monkeypatch.setenv('ANTHROPIC_API_KEY', 'sk-ant-test-key')
        from src.cli.cli import InteractiveCLI
        return InteractiveCLI()

    @pytest.mark.integration
    def test_help_command(self, cli_instance):
        """Test /help command execution."""
        # Mock the display method
        with patch.object(cli_instance, '_display_help') as mock_help:
            cli_instance._handle_command('/help')
            mock_help.assert_called_once()

    @pytest.mark.integration
    def test_history_command(self, cli_instance):
        """Test /history command execution."""
        with patch.object(cli_instance, '_display_history') as mock_history:
            cli_instance._handle_command('/history')
            mock_history.assert_called_once()

    @pytest.mark.integration
    def test_clear_command(self, cli_instance):
        """Test /clear command execution."""
        # Add some history first
        cli_instance.agent.process_request("test")

        # Clear it
        cli_instance._handle_command('/clear')

        # History should be empty
        history = cli_instance.agent.get_conversation_history()
        assert len(history) == 0

    @pytest.mark.integration
    def test_exit_command(self, cli_instance):
        """Test /exit command execution."""
        cli_instance.running = True

        with patch.object(cli_instance, '_handle_exit') as mock_exit:
            cli_instance._handle_command('/exit')
            mock_exit.assert_called_once()

    @pytest.mark.integration
    def test_unknown_command(self, cli_instance):
        """Test handling of unknown commands."""
        with patch.object(cli_instance, '_print_warning') as mock_warning:
            cli_instance._handle_command('/unknown')
            mock_warning.assert_called_once()

            # Check that warning mentions the command
            call_args = mock_warning.call_args[0]
            assert 'unknown' in call_args[0].lower()

    @pytest.mark.integration
    def test_command_case_insensitivity(self, cli_instance):
        """Test that commands are case-insensitive."""
        with patch.object(cli_instance, '_display_help') as mock_help:
            # Try different cases
            cli_instance._handle_command('/HELP')
            cli_instance._handle_command('/Help')
            cli_instance._handle_command('/help')

            # All should work
            assert mock_help.call_count == 3


# ============================================================================
# Request Handling Tests
# ============================================================================

class TestCLIRequestHandling:
    """
    Test that CLI correctly handles user requests.
    """

    @pytest.fixture
    def cli_instance(self, monkeypatch):
        """Provide a CLI instance."""
        monkeypatch.setenv('ANTHROPIC_API_KEY', 'sk-ant-test-key')
        from src.cli.cli import InteractiveCLI
        return InteractiveCLI()

    @pytest.mark.integration
    def test_handle_natural_language_request(self, cli_instance):
        """Test handling natural language requests."""
        # Mock the agent's response
        with patch.object(cli_instance.agent, 'process_request', return_value='Test response'):
            with patch.object(cli_instance, '_display_response') as mock_display:
                cli_instance._handle_request("I want to send SMS")

                # Agent should be called
                cli_instance.agent.process_request.assert_called_once_with("I want to send SMS")

                # Response should be displayed
                mock_display.assert_called_once_with('Test response')

    @pytest.mark.integration
    def test_handle_request_with_error(self, cli_instance):
        """Test graceful error handling during request processing."""
        # Mock agent to raise error
        with patch.object(cli_instance.agent, 'process_request', side_effect=Exception("Test error")):
            with patch.object(cli_instance, '_print_error') as mock_error:
                cli_instance._handle_request("test")

                # Error should be displayed
                mock_error.assert_called_once()


# ============================================================================
# Response Formatting Tests
# ============================================================================

class TestCLIResponseFormatting:
    """
    Test that CLI correctly formats responses.
    """

    @pytest.fixture
    def cli_instance(self, monkeypatch):
        """Provide a CLI instance."""
        monkeypatch.setenv('ANTHROPIC_API_KEY', 'sk-ant-test-key')
        from src.cli.cli import InteractiveCLI
        return InteractiveCLI()

    @pytest.mark.integration
    def test_display_simple_response(self, cli_instance):
        """Test displaying a simple text response."""
        response = "This is a simple response without code."

        # Should not crash
        try:
            cli_instance._display_response(response)
            success = True
        except:
            success = False

        assert success, "Simple response display should not crash"

    @pytest.mark.integration
    def test_display_response_with_code(self, cli_instance):
        """Test displaying response with code blocks."""
        response = """
Here's the code:

```python
def hello():
    print("Hello, World!")
```

That's it!
"""

        # Should handle code blocks
        try:
            cli_instance._display_response(response)
            success = True
        except:
            success = False

        assert success, "Response with code should display correctly"

    @pytest.mark.integration
    def test_display_response_with_multiple_code_blocks(self, cli_instance):
        """Test displaying response with multiple code blocks."""
        response = """
First example:

```python
print("Hello")
```

Second example:

```python
print("World")
```
"""

        # Should handle multiple code blocks
        try:
            cli_instance._display_response(response)
            success = True
        except:
            success = False

        assert success, "Multiple code blocks should display correctly"


# ============================================================================
# Session Management Tests
# ============================================================================

class TestCLISessionManagement:
    """
    Test CLI session management features.
    """

    @pytest.fixture
    def cli_instance(self, monkeypatch):
        """Provide a CLI instance."""
        monkeypatch.setenv('ANTHROPIC_API_KEY', 'sk-ant-test-key')
        from src.cli.cli import InteractiveCLI
        return InteractiveCLI()

    @pytest.mark.integration
    def test_session_state_initialization(self, cli_instance):
        """Test that session state is initialized correctly."""
        assert cli_instance.command_count == 0
        assert cli_instance.session_start is not None
        assert cli_instance.running is False

    @pytest.mark.integration
    def test_conversation_history_tracking(self, cli_instance):
        """Test that conversation history is tracked."""
        # Make a request
        with patch.object(cli_instance.agent, 'process_request', return_value='Response'):
            with patch.object(cli_instance, '_display_response'):
                cli_instance._handle_request("Test request")

        # History should be recorded
        history = cli_instance.agent.get_conversation_history()
        assert len(history) > 0

        # User message should be in history
        user_messages = [h for h in history if h['role'] == 'user']
        assert len(user_messages) > 0
        assert user_messages[0]['content'] == "Test request"

    @pytest.mark.integration
    def test_history_display_when_empty(self, cli_instance):
        """Test displaying history when it's empty."""
        with patch.object(cli_instance, '_print_info') as mock_info:
            cli_instance._display_history()
            mock_info.assert_called_once()

            # Should mention no history
            call_args = mock_info.call_args[0]
            assert 'no' in call_args[0].lower() or 'empty' in call_args[0].lower()

    @pytest.mark.integration
    def test_history_display_with_content(self, cli_instance):
        """Test displaying history with content."""
        # Add some history
        with patch.object(cli_instance.agent, 'process_request', return_value='Response'):
            with patch.object(cli_instance, '_display_response'):
                cli_instance._handle_request("Test request")

        # Display history should work
        try:
            cli_instance._display_history()
            success = True
        except:
            success = False

        assert success, "Displaying history should not crash"


# ============================================================================
# Error Display Tests
# ============================================================================

class TestCLIErrorDisplay:
    """
    Test CLI error display functionality.
    """

    @pytest.fixture
    def cli_instance(self, monkeypatch):
        """Provide a CLI instance."""
        monkeypatch.setenv('ANTHROPIC_API_KEY', 'sk-ant-test-key')
        from src.cli.cli import InteractiveCLI
        return InteractiveCLI()

    @pytest.mark.integration
    def test_error_display_with_suggestion(self, cli_instance):
        """Test error display with suggestion."""
        # Should not crash
        try:
            cli_instance._print_error(
                "Test Error",
                "Something went wrong",
                "Try this fix"
            )
            success = True
        except:
            success = False

        assert success, "Error display should not crash"

    @pytest.mark.integration
    def test_error_display_without_suggestion(self, cli_instance):
        """Test error display without suggestion."""
        try:
            cli_instance._print_error(
                "Test Error",
                "Something went wrong"
            )
            success = True
        except:
            success = False

        assert success, "Error display without suggestion should work"

    @pytest.mark.integration
    def test_warning_display(self, cli_instance):
        """Test warning display."""
        try:
            cli_instance._print_warning("Warning Title", "Warning message")
            success = True
        except:
            success = False

        assert success, "Warning display should not crash"

    @pytest.mark.integration
    def test_success_display(self, cli_instance):
        """Test success message display."""
        try:
            cli_instance._print_success("Operation successful")
            success = True
        except:
            success = False

        assert success, "Success display should not crash"

    @pytest.mark.integration
    def test_info_display(self, cli_instance):
        """Test info message display."""
        try:
            cli_instance._print_info("Information message")
            success = True
        except:
            success = False

        assert success, "Info display should not crash"


# ============================================================================
# Graceful Degradation Tests
# ============================================================================

class TestCLIGracefulDegradation:
    """
    Test that CLI works even when Rich is not available.
    """

    @pytest.mark.integration
    def test_cli_works_without_rich(self, monkeypatch):
        """
        Test that CLI functions in plain text mode.

        This is important for environments where Rich can't be installed.
        """
        monkeypatch.setenv('ANTHROPIC_API_KEY', 'sk-ant-test-key')

        # Temporarily make Rich unavailable
        import sys
        import src.cli.cli as cli_module

        # Save original
        original_rich_available = cli_module.RICH_AVAILABLE

        try:
            # Disable Rich
            cli_module.RICH_AVAILABLE = False

            from src.cli.cli import InteractiveCLI

            # CLI should still initialize
            cli = InteractiveCLI()
            assert cli is not None

            # Basic operations should work
            cli._print_info("Test message")
            cli._print_success("Test success")
            cli._print_error("Test Error", "Error message")

            # All should complete without crashing
            assert True

        finally:
            # Restore original value
            cli_module.RICH_AVAILABLE = original_rich_available


# ============================================================================
# Integration with Agent Tests
# ============================================================================

class TestCLIAgentIntegration:
    """
    Test that CLI correctly integrates with the agent.
    """

    @pytest.fixture
    def cli_instance(self, monkeypatch):
        """Provide a CLI instance."""
        monkeypatch.setenv('ANTHROPIC_API_KEY', 'sk-ant-test-key')
        from src.cli.cli import InteractiveCLI
        return InteractiveCLI()

    @pytest.mark.integration
    def test_cli_passes_request_to_agent(self, cli_instance):
        """Test that CLI correctly passes requests to agent."""
        test_request = "I want to send SMS"

        with patch.object(cli_instance.agent, 'process_request', return_value='Response') as mock_process:
            with patch.object(cli_instance, '_display_response'):
                cli_instance._handle_request(test_request)

                # Agent's process_request should be called with exact request
                mock_process.assert_called_once_with(test_request)

    @pytest.mark.integration
    def test_cli_displays_agent_response(self, cli_instance):
        """Test that CLI displays the agent's response."""
        agent_response = "This is the agent's response"

        with patch.object(cli_instance.agent, 'process_request', return_value=agent_response):
            with patch.object(cli_instance, '_display_response') as mock_display:
                cli_instance._handle_request("test")

                # Display should be called with agent's response
                mock_display.assert_called_once_with(agent_response)

    @pytest.mark.integration
    def test_cli_handles_agent_errors(self, cli_instance):
        """Test that CLI handles agent errors gracefully."""
        from src.agent.claude_agent import ClaudeAgentError

        # Mock agent to raise error
        with patch.object(cli_instance.agent, 'process_request', side_effect=ClaudeAgentError("Test error")):
            with patch.object(cli_instance, '_print_error') as mock_error:
                cli_instance._handle_request("test")

                # Error should be displayed
                mock_error.assert_called_once()

                # Check error message mentions the error
                call_args = mock_error.call_args[0]
                assert 'error' in str(call_args).lower()


if __name__ == "__main__":
    """
    Run these tests directly with:
        python tests/integration/test_cli_integration.py
    """
    pytest.main([__file__, '-v'])
