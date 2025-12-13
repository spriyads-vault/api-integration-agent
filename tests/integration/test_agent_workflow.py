"""
Agent Workflow Integration Tests

Tests that verify the complete agent ReAct loop and workflow.

These tests:
- Test the full agent decision-making process
- Verify tool execution in sequence
- Check context updates
- Test conversation history
- Validate end-to-end flows

We test with the base (rule-based) agent to avoid API costs,
but the patterns apply to the Claude-powered agent as well.

Run with:
    pytest tests/integration/test_agent_workflow.py -v
"""

import pytest
from typing import Dict, Any


# ============================================================================
# Base Agent Workflow Tests
# ============================================================================

class TestBaseAgentWorkflow:
    """
    Test the rule-based agent's ReAct workflow.

    These tests verify the agent's decision-making logic:
    - Think → Act → Observe → Update loop
    - Tool sequencing
    - Context management
    - Response generation
    """

    @pytest.mark.integration
    def test_complete_sms_workflow(self, base_agent):
        """
        Test complete workflow for SMS request.

        Expected flow:
        1. User: "I want to send SMS"
        2. Agent thinks: Need to find API
        3. Agent acts: Use pattern_matcher
        4. Agent observes: Found Twilio
        5. Agent thinks: Need documentation
        6. Agent acts: Use doc_fetcher (would fail without network)
        7. Agent thinks: Generate code
        8. Agent acts: Use code_generator
        9. Agent returns: Complete response

        Note: Doc fetcher will fail without network, which is expected.
        The important part is that the agent follows the right flow.
        """
        response = base_agent.process_request("I want to send SMS messages")

        # Agent should return a response (not crash)
        assert response is not None
        assert isinstance(response, str)
        assert len(response) > 0

        # Response should mention the matched API
        assert 'Twilio' in response or 'twilio' in response, \
            "Response should mention Twilio for SMS"

        # Response should include code (since code_generator doesn't need network)
        assert 'import' in response, "Response should include generated code"
        assert 'def ' in response, "Response should include function definition"

    @pytest.mark.integration
    def test_complete_payment_workflow(self, base_agent):
        """Test complete workflow for payment request."""
        response = base_agent.process_request("I need to accept credit card payments")

        assert response is not None
        assert 'Stripe' in response or 'stripe' in response, \
            "Response should mention Stripe for payments"

        # Should include code
        assert 'import' in response

    @pytest.mark.integration
    def test_agent_conversation_history(self, base_agent):
        """
        Test that agent maintains conversation history.

        This is crucial for follow-up questions.
        """
        # First request
        response1 = base_agent.process_request("I want to send SMS")

        # Check history was recorded
        history = base_agent.get_conversation_history()
        assert len(history) > 0, "History should be recorded"

        # Should have at least user message
        user_messages = [h for h in history if h['role'] == 'user']
        assert len(user_messages) >= 1, "User message should be in history"

        # First user message should match request
        assert user_messages[0]['content'] == "I want to send SMS"

        # Second request (agent should have context from first)
        response2 = base_agent.process_request("Tell me more about authentication")

        # History should have both requests
        history = base_agent.get_conversation_history()
        user_messages = [h for h in history if h['role'] == 'user']
        assert len(user_messages) >= 2, "Both requests should be in history"

    @pytest.mark.integration
    def test_agent_clear_history(self, base_agent):
        """Test that clearing history works correctly."""
        # Make a request
        base_agent.process_request("I want to send SMS")

        # Verify history exists
        history = base_agent.get_conversation_history()
        assert len(history) > 0

        # Clear history
        base_agent.clear_history()

        # Verify history is empty
        history = base_agent.get_conversation_history()
        assert len(history) == 0, "History should be empty after clear"

    @pytest.mark.integration
    def test_agent_max_iterations(self, base_agent):
        """
        Test that agent respects max iterations limit.

        This prevents infinite loops.
        """
        # The base agent should complete within max_iterations
        # (default is 10)
        response = base_agent.process_request("I want to send SMS")

        # Should get a response, not hit max iterations
        # (since SMS flow is simple: match, fetch, generate, done)
        assert response is not None

        # If it did hit max iterations, response would indicate that
        # But for this simple request, it shouldn't
        assert "maximum" not in response.lower() or "iterations" not in response.lower(), \
            "Agent shouldn't hit max iterations for simple request"


# ============================================================================
# Claude Agent Workflow Tests (Mocked)
# ============================================================================

class TestClaudeAgentWorkflow:
    """
    Test the Claude-powered agent workflow with mocked API responses.

    These tests verify:
    - Tool calling flow
    - Message formatting
    - Error handling
    - Multi-turn conversations
    """

    @pytest.mark.integration
    def test_claude_agent_single_tool_use(
        self,
        claude_agent_with_mock,
        mock_claude_client,
        mock_pattern_matcher_result
    ):
        """
        Test Claude agent with a single tool use.

        Flow:
        1. User request → Claude API
        2. Claude requests tool use
        3. Agent executes tool
        4. Agent sends result to Claude
        5. Claude returns final response
        """
        # Configure mock to request pattern_matcher, then finish
        tool_use_block = type('obj', (object,), {
            'type': 'tool_use',
            'id': 'toolu_123',
            'name': 'pattern_matcher',
            'input': {'user_query': 'send SMS'}
        })()

        text_block1 = type('obj', (object,), {
            'type': 'text',
            'text': 'Let me find the right API...'
        })()

        text_block2 = type('obj', (object,), {
            'type': 'text',
            'text': 'I recommend Twilio for SMS.'
        })()

        # First call: Claude requests tool
        first_response = type('obj', (object,), {
            'stop_reason': 'tool_use',
            'content': [text_block1, tool_use_block]
        })()

        # Second call: Claude finishes
        second_response = type('obj', (object,), {
            'stop_reason': 'end_turn',
            'content': [text_block2]
        })()

        # Configure mock to return these responses in sequence
        mock_claude_client.messages.create.side_effect = [
            first_response,
            second_response
        ]

        # Process request
        response = claude_agent_with_mock.process_request("I want to send SMS")

        # Verify we got a response
        assert response is not None
        assert isinstance(response, str)
        assert len(response) > 0

        # Verify Claude API was called twice
        assert mock_claude_client.messages.create.call_count == 2

    @pytest.mark.integration
    def test_claude_agent_multiple_tool_uses(
        self,
        claude_agent_with_mock,
        mock_claude_client
    ):
        """
        Test Claude agent with multiple tool uses in sequence.

        Simulates the full ReAct loop:
        1. pattern_matcher
        2. doc_fetcher
        3. code_generator
        4. final response
        """
        # Create mock responses for each step
        responses = []

        # Step 1: Request pattern_matcher
        tool_use_1 = type('obj', (object,), {
            'type': 'tool_use',
            'id': 'toolu_1',
            'name': 'pattern_matcher',
            'input': {'user_query': 'send SMS'}
        })()

        responses.append(type('obj', (object,), {
            'stop_reason': 'tool_use',
            'content': [tool_use_1]
        })())

        # Step 2: Request doc_fetcher
        tool_use_2 = type('obj', (object,), {
            'type': 'tool_use',
            'id': 'toolu_2',
            'name': 'doc_fetcher',
            'input': {'api_name': 'Twilio'}
        })()

        responses.append(type('obj', (object,), {
            'stop_reason': 'tool_use',
            'content': [tool_use_2]
        })())

        # Step 3: Request code_generator
        tool_use_3 = type('obj', (object,), {
            'type': 'tool_use',
            'id': 'toolu_3',
            'name': 'code_generator',
            'input': {'api_name': 'Twilio', 'use_case': 'send SMS'}
        })()

        responses.append(type('obj', (object,), {
            'stop_reason': 'tool_use',
            'content': [tool_use_3]
        })())

        # Step 4: Final response
        final_text = type('obj', (object,), {
            'type': 'text',
            'text': 'Here is your Twilio integration code...'
        })()

        responses.append(type('obj', (object,), {
            'stop_reason': 'end_turn',
            'content': [final_text]
        })())

        # Configure mock
        mock_claude_client.messages.create.side_effect = responses

        # Process request
        response = claude_agent_with_mock.process_request("I want to send SMS")

        # Verify we got a response
        assert response is not None

        # Verify all tool steps were executed
        # Should have called Claude API 4 times (3 tool uses + 1 final)
        assert mock_claude_client.messages.create.call_count == 4

    @pytest.mark.integration
    def test_claude_agent_error_handling(
        self,
        claude_agent_with_mock,
        mock_claude_client
    ):
        """
        Test Claude agent handles API errors gracefully.
        """
        # Configure mock to raise an API error
        from src.agent.claude_agent import anthropic

        mock_claude_client.messages.create.side_effect = anthropic.APIError(
            "API rate limit exceeded"
        )

        # Process request
        response = claude_agent_with_mock.process_request("I want to send SMS")

        # Should return error message, not crash
        assert response is not None
        assert 'error' in response.lower() or 'API' in response

    @pytest.mark.integration
    def test_claude_agent_max_iterations_protection(
        self,
        claude_agent_with_mock,
        mock_claude_client
    ):
        """
        Test that agent stops after max iterations.

        This prevents infinite loops if Claude keeps requesting tools.
        """
        # Configure mock to always request tools (never end_turn)
        tool_use = type('obj', (object,), {
            'type': 'tool_use',
            'id': 'toolu_loop',
            'name': 'pattern_matcher',
            'input': {'user_query': 'test'}
        })()

        loop_response = type('obj', (object,), {
            'stop_reason': 'tool_use',
            'content': [tool_use]
        })()

        # Always return tool_use
        mock_claude_client.messages.create.return_value = loop_response

        # Process request
        response = claude_agent_with_mock.process_request("test")

        # Should hit max iterations and return appropriate message
        assert response is not None
        assert 'maximum' in response.lower() or 'reasoning steps' in response.lower()

        # Should have called API max_iterations times
        assert mock_claude_client.messages.create.call_count == claude_agent_with_mock.max_iterations


# ============================================================================
# Multi-Request Workflow Tests
# ============================================================================

class TestMultiRequestWorkflows:
    """
    Test scenarios with multiple user requests in sequence.

    These tests verify:
    - Context preservation
    - Follow-up question handling
    - Conversation flow
    """

    @pytest.mark.integration
    def test_followup_question_workflow(self, base_agent):
        """
        Test that agent handles follow-up questions with context.

        User: "I want to send SMS"
        Agent: [responds with Twilio info]
        User: "How do I authenticate?" (follow-up)
        Agent: [responds about Twilio auth, using context]
        """
        # First request
        response1 = base_agent.process_request("I want to send SMS")
        assert 'Twilio' in response1

        # Follow-up question
        # Agent should remember we're talking about Twilio/SMS
        response2 = base_agent.process_request("How do I authenticate?")

        # Response should be relevant to authentication
        # (May mention API keys, tokens, etc.)
        assert response2 is not None
        assert len(response2) > 0

    @pytest.mark.integration
    def test_multiple_different_apis_workflow(self, base_agent):
        """
        Test handling multiple different API requests in same session.

        User: "I want to send SMS"
        Agent: [Twilio]
        User: "Now I need payment processing"
        Agent: [Stripe]
        """
        # First API
        response1 = base_agent.process_request("I want to send SMS")
        assert 'Twilio' in response1

        # Clear history to start fresh
        # (In real usage, user might want to switch topics)
        base_agent.clear_history()

        # Second API
        response2 = base_agent.process_request("I need payment processing")
        assert 'Stripe' in response2

        # Responses should be different
        assert response1 != response2


# ============================================================================
# Edge Case Workflow Tests
# ============================================================================

class TestEdgeCaseWorkflows:
    """
    Test edge cases and unusual scenarios.

    These tests verify robust error handling and graceful degradation.
    """

    @pytest.mark.integration
    def test_empty_request_handling(self, base_agent):
        """Test handling of empty request."""
        response = base_agent.process_request("")

        # Should handle gracefully
        assert response is not None
        # May return error message or prompt for input

    @pytest.mark.integration
    def test_very_long_request_handling(self, base_agent):
        """Test handling of very long requests."""
        long_request = "I want to " + " and ".join(["send SMS"] * 50)

        response = base_agent.process_request(long_request)

        # Should handle gracefully, not crash
        assert response is not None

    @pytest.mark.integration
    def test_special_characters_in_request(self, base_agent):
        """Test handling of special characters."""
        requests_with_special_chars = [
            "I want to send SMS!!! Really!",
            "Can you help with payments? (Stripe preferred)",
            "Email integration: SendGrid or alternatives?",
        ]

        for request in requests_with_special_chars:
            response = base_agent.process_request(request)
            assert response is not None

    @pytest.mark.integration
    def test_request_with_code_snippets(self, base_agent):
        """Test request that includes code snippets."""
        request = """
        I want to send SMS like this:

        ```python
        send_sms("+1234567890", "Hello")
        ```

        How do I implement this?
        """

        response = base_agent.process_request(request)

        # Should handle gracefully
        assert response is not None


# ============================================================================
# Performance Workflow Tests
# ============================================================================

class TestWorkflowPerformance:
    """
    Test workflow performance and resource usage.
    """

    @pytest.mark.integration
    @pytest.mark.slow
    def test_agent_workflow_completes_quickly(self, base_agent):
        """
        Test that agent workflow completes in reasonable time.

        Most requests should complete within a few seconds
        (excluding network calls to fetch docs).
        """
        import time

        test_requests = [
            "I want to send SMS",
            "I need payment processing",
            "Send emails to users",
        ]

        times = []

        for request in test_requests:
            # Clear history between requests for isolation
            base_agent.clear_history()

            start_time = time.time()
            response = base_agent.process_request(request)
            elapsed_time = time.time() - start_time

            times.append(elapsed_time)

            # Each request should complete (even if some tools fail)
            assert response is not None

        avg_time = sum(times) / len(times)

        # Should complete quickly (excluding network fetches)
        # Pattern matching + code generation should be fast
        assert avg_time < 5.0, \
            f"Agent too slow: {avg_time:.2f}s average"

    @pytest.mark.integration
    @pytest.mark.slow
    def test_conversation_history_memory_usage(self, base_agent):
        """
        Test that conversation history doesn't grow unbounded.

        After many requests, history should still be manageable.
        """
        # Make many requests
        for i in range(20):
            base_agent.process_request(f"Request number {i}")

        # Check history size
        history = base_agent.get_conversation_history()

        # History should exist but not be excessive
        # Each request adds multiple entries (user, agent, tool messages)
        # 20 requests * ~5 entries each = ~100 entries is reasonable
        assert len(history) < 200, \
            f"History too large: {len(history)} entries"


if __name__ == "__main__":
    """
    Run these tests directly with:
        python tests/integration/test_agent_workflow.py
    """
    pytest.main([__file__, '-v'])
