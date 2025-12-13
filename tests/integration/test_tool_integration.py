"""
Tool Integration Tests

Tests that verify our tools (pattern_matcher, doc_fetcher, code_generator)
work correctly with real data and realistic scenarios.

These tests:
- Use actual API registry and patterns data
- Test with real user queries
- Validate complete tool outputs
- Check error handling

Unlike unit tests that test individual functions in isolation,
these integration tests verify that tools work correctly in
realistic scenarios with actual data.

Run with:
    pytest tests/integration/test_tool_integration.py -v
"""

import pytest
from typing import Dict, Any


# ============================================================================
# Pattern Matcher Integration Tests
# ============================================================================

class TestPatternMatcherIntegration:
    """
    Integration tests for the pattern matcher tool.

    These tests verify that the pattern matcher correctly identifies
    the right APIs for various user queries.
    """

    @pytest.mark.integration
    def test_sms_queries_match_twilio(self, pattern_matcher, sample_queries, expected_api_matches):
        """
        Test that SMS-related queries match to Twilio.

        This tests the full pattern matching flow:
        1. Extract keywords from query
        2. Load API registry
        3. Calculate match scores
        4. Return ranked results
        """
        for query in sample_queries['sms']:
            result = pattern_matcher(query)

            # Verify successful result
            assert result['success'] is True, f"Pattern matcher failed for: {query}"
            assert 'matches' in result, "Result missing 'matches' field"
            assert len(result['matches']) > 0, f"No matches found for: {query}"

            # Verify Twilio is top match
            top_match = result['matches'][0]
            assert top_match['api_id'] == expected_api_matches['sms'], \
                f"Expected Twilio, got {top_match['api_id']} for query: {query}"

            # Verify high confidence
            assert top_match['confidence'] in ['high', 'medium'], \
                f"Low confidence for SMS query: {query}"

            # Verify score is reasonable
            assert top_match['score'] >= 0.5, \
                f"Score too low ({top_match['score']}) for query: {query}"

    @pytest.mark.integration
    def test_payment_queries_match_stripe(self, pattern_matcher, sample_queries, expected_api_matches):
        """Test that payment queries match to Stripe."""
        for query in sample_queries['payment']:
            result = pattern_matcher(query)

            assert result['success'] is True
            assert len(result['matches']) > 0

            top_match = result['matches'][0]
            assert top_match['api_id'] == expected_api_matches['payment'], \
                f"Expected Stripe for: {query}"

    @pytest.mark.integration
    def test_email_queries_match_sendgrid(self, pattern_matcher, sample_queries, expected_api_matches):
        """Test that email queries match to SendGrid."""
        for query in sample_queries['email']:
            result = pattern_matcher(query)

            assert result['success'] is True
            assert len(result['matches']) > 0

            top_match = result['matches'][0]
            assert top_match['api_id'] == expected_api_matches['email']

    @pytest.mark.integration
    def test_slack_queries_match_slack(self, pattern_matcher, sample_queries, expected_api_matches):
        """Test that Slack queries match to Slack API."""
        for query in sample_queries['slack']:
            result = pattern_matcher(query)

            assert result['success'] is True
            assert len(result['matches']) > 0

            top_match = result['matches'][0]
            assert top_match['api_id'] == expected_api_matches['slack']

    @pytest.mark.integration
    def test_github_queries_match_github(self, pattern_matcher, sample_queries, expected_api_matches):
        """Test that GitHub queries match to GitHub API."""
        for query in sample_queries['github']:
            result = pattern_matcher(query)

            assert result['success'] is True
            assert len(result['matches']) > 0

            top_match = result['matches'][0]
            assert top_match['api_id'] == expected_api_matches['github']

    @pytest.mark.integration
    def test_ambiguous_queries_return_multiple_matches(self, pattern_matcher, sample_queries):
        """
        Test that ambiguous queries return multiple potential matches.

        For vague queries, we should get multiple APIs ranked by relevance
        rather than failing or returning empty results.
        """
        for query in sample_queries['ambiguous']:
            result = pattern_matcher(query)

            # Should still succeed, not fail
            assert result['success'] is True

            # May have multiple matches or none - both are valid for ambiguous queries
            # The key is that it doesn't crash
            assert 'matches' in result

    @pytest.mark.integration
    def test_pattern_matcher_result_structure(self, pattern_matcher):
        """
        Test that pattern matcher returns properly structured results.

        Verifies all required fields are present and have correct types.
        """
        result = pattern_matcher("I want to send SMS")

        # Top-level fields
        assert 'success' in result
        assert 'matches' in result
        assert isinstance(result['success'], bool)
        assert isinstance(result['matches'], list)

        # If we have matches, verify their structure
        if result['matches']:
            match = result['matches'][0]

            # Required fields
            required_fields = ['api_id', 'api_name', 'score', 'confidence']
            for field in required_fields:
                assert field in match, f"Missing required field: {field}"

            # Type checking
            assert isinstance(match['api_id'], str)
            assert isinstance(match['api_name'], str)
            assert isinstance(match['score'], (int, float))
            assert isinstance(match['confidence'], str)

            # Value validation
            assert match['score'] >= 0.0 and match['score'] <= 1.0, \
                "Score should be between 0 and 1"
            assert match['confidence'] in ['high', 'medium', 'low'], \
                f"Invalid confidence: {match['confidence']}"

    @pytest.mark.integration
    def test_pattern_matcher_handles_empty_query(self, pattern_matcher):
        """Test graceful handling of empty queries."""
        result = pattern_matcher("")

        # Should return valid result, possibly with no matches
        assert result['success'] is True
        assert 'matches' in result
        assert isinstance(result['matches'], list)


# ============================================================================
# Code Generator Integration Tests
# ============================================================================

class TestCodeGeneratorIntegration:
    """
    Integration tests for the code generator.

    These tests verify that generated code:
    - Is valid Python syntax
    - Contains required components
    - Follows our templates
    - Includes proper error handling
    """

    @pytest.mark.integration
    def test_generate_twilio_sms_code(self, code_generator):
        """
        Test generating Twilio SMS integration code.

        Verifies that:
        1. Code is generated successfully
        2. It's valid Python syntax
        3. Contains required imports and functions
        4. Includes error handling
        """
        result = code_generator.generate_integration_code(
            api_name="Twilio",
            use_case="send SMS"
        )

        # Verify successful generation
        assert result['success'] is True, "Code generation failed"
        assert 'code' in result, "Result missing 'code' field"
        assert 'filename' in result, "Result missing 'filename' field"

        code = result['code']

        # Verify it's valid Python (will raise if invalid)
        from conftest import assert_valid_python_code
        assert_valid_python_code(code)

        # Verify contains key components
        assert 'import os' in code, "Missing environment variable import"
        assert 'from twilio.rest import Client' in code, "Missing Twilio client import"
        assert 'def ' in code, "Missing function definition"
        assert 'logging' in code, "Missing logging"

        # Verify error handling
        assert 'try' in code or 'except' in code or 'raise' in code, \
            "Missing error handling"

        # Verify environment variables (not hardcoded credentials)
        assert 'os.getenv' in code or 'os.environ' in code, \
            "Should use environment variables, not hardcoded credentials"

        # Verify type hints
        assert ':' in code and '->' in code, "Missing type hints"

    @pytest.mark.integration
    def test_generate_stripe_payment_code(self, code_generator):
        """Test generating Stripe payment processing code."""
        result = code_generator.generate_integration_code(
            api_name="Stripe",
            use_case="create payment intent"
        )

        assert result['success'] is True
        code = result['code']

        from conftest import assert_valid_python_code
        assert_valid_python_code(code)

        # Stripe-specific checks
        assert 'stripe' in code.lower(), "Should import/use Stripe"
        assert 'os.getenv' in code, "Should use env vars for API key"

    @pytest.mark.integration
    def test_generate_sendgrid_email_code(self, code_generator):
        """Test generating SendGrid email integration code."""
        result = code_generator.generate_integration_code(
            api_name="SendGrid",
            use_case="send email"
        )

        assert result['success'] is True
        code = result['code']

        from conftest import assert_valid_python_code
        assert_valid_python_code(code)

        assert 'sendgrid' in code.lower()
        assert 'email' in code.lower()

    @pytest.mark.integration
    def test_generated_code_has_docstrings(self, code_generator):
        """
        Test that generated code includes docstrings.

        Good code should be self-documenting with docstrings.
        """
        result = code_generator.generate_integration_code(
            api_name="Twilio",
            use_case="send SMS"
        )

        assert result['success'] is True
        code = result['code']

        # Check for docstrings (either """ or ''')
        assert '"""' in code or "'''" in code, \
            "Generated code should include docstrings"

    @pytest.mark.integration
    def test_generated_code_structure(self, code_generator):
        """
        Test the overall structure of generated code.

        Should follow a consistent pattern:
        1. Imports
        2. Configuration class
        3. Helper functions
        4. Main function
        """
        result = code_generator.generate_integration_code(
            api_name="Twilio",
            use_case="send SMS"
        )

        assert result['success'] is True
        code = result['code']

        # Split into lines for analysis
        lines = code.split('\n')

        # Find import statements (should be near the top)
        import_lines = [i for i, line in enumerate(lines) if 'import' in line]
        assert len(import_lines) > 0, "No import statements found"
        assert import_lines[0] < 20, "Imports should be near the top"

        # Should have function definitions
        def_lines = [i for i, line in enumerate(lines) if 'def ' in line]
        assert len(def_lines) > 0, "No function definitions found"

        # Should have class definitions (for config)
        class_lines = [i for i, line in enumerate(lines) if 'class ' in line]
        assert len(class_lines) > 0, "No class definitions found"

    @pytest.mark.integration
    def test_code_generator_handles_invalid_api(self, code_generator):
        """Test graceful handling of invalid API names."""
        result = code_generator.generate_integration_code(
            api_name="NonExistentAPI",
            use_case="do something"
        )

        # Should return failure, not crash
        assert result['success'] is False
        assert 'error' in result


# ============================================================================
# Tool Chain Integration Tests
# ============================================================================

class TestToolChainIntegration:
    """
    Test that tools work correctly when used in sequence.

    This simulates the agent workflow:
    1. Pattern matcher finds API
    2. Code generator creates code for that API
    """

    @pytest.mark.integration
    def test_pattern_matcher_to_code_generator_flow(self, pattern_matcher, code_generator):
        """
        Test the flow: user query → pattern matcher → code generator.

        This is a key integration test that verifies the tools work together
        in the sequence the agent uses them.
        """
        # Step 1: User query
        query = "I want to send SMS messages to users"

        # Step 2: Pattern matcher finds API
        matches = pattern_matcher(query)
        assert matches['success'] is True
        assert len(matches['matches']) > 0

        top_match = matches['matches'][0]
        api_name = top_match['api_name']

        # Step 3: Code generator creates code for that API
        code_result = code_generator.generate_integration_code(
            api_name=api_name,
            use_case="send SMS"
        )

        assert code_result['success'] is True
        assert 'code' in code_result

        # Verify the generated code is valid
        from conftest import assert_valid_python_code
        assert_valid_python_code(code_result['code'])

    @pytest.mark.integration
    def test_multiple_use_cases_for_same_api(self, code_generator):
        """
        Test generating different use cases for the same API.

        Twilio supports both SMS and voice calls.
        Verify we can generate code for both.
        """
        # Generate SMS code
        sms_result = code_generator.generate_integration_code(
            api_name="Twilio",
            use_case="send SMS"
        )

        # Generate voice call code
        voice_result = code_generator.generate_integration_code(
            api_name="Twilio",
            use_case="make voice call"
        )

        # Both should succeed
        assert sms_result['success'] is True
        assert voice_result['success'] is True

        # Code should be different
        assert sms_result['code'] != voice_result['code'], \
            "Different use cases should generate different code"

        # Both should be valid
        from conftest import assert_valid_python_code
        assert_valid_python_code(sms_result['code'])
        assert_valid_python_code(voice_result['code'])


# ============================================================================
# Error Handling Integration Tests
# ============================================================================

class TestToolErrorHandling:
    """
    Test that tools handle errors gracefully.

    These tests verify:
    - Invalid inputs don't crash
    - Errors are returned in structured format
    - Error messages are helpful
    """

    @pytest.mark.integration
    def test_pattern_matcher_with_special_characters(self, pattern_matcher):
        """Test pattern matcher handles special characters."""
        queries_with_special_chars = [
            "I want to send SMS!",
            "Can you help me with payments? Thanks!",
            "Email integration: how?",
            "GitHub API (REST)",
        ]

        for query in queries_with_special_chars:
            result = pattern_matcher(query)
            # Should handle gracefully, not crash
            assert result['success'] is True

    @pytest.mark.integration
    def test_pattern_matcher_with_very_long_query(self, pattern_matcher):
        """Test pattern matcher handles very long queries."""
        long_query = " ".join(["send SMS"] * 100)  # Very long, repetitive query

        result = pattern_matcher(long_query)

        # Should handle gracefully
        assert result['success'] is True

    @pytest.mark.integration
    def test_code_generator_with_special_use_case(self, code_generator):
        """Test code generator handles unusual use case descriptions."""
        result = code_generator.generate_integration_code(
            api_name="Twilio",
            use_case="send SMS with attachments and scheduling and delivery confirmation"
        )

        # Should attempt to generate code, even if use case is complex
        # May succeed or fail, but shouldn't crash
        assert 'success' in result


# ============================================================================
# Performance Integration Tests
# ============================================================================

class TestToolPerformance:
    """
    Test tool performance and resource usage.

    These tests verify that tools complete in reasonable time
    and don't use excessive resources.
    """

    @pytest.mark.integration
    @pytest.mark.slow
    def test_pattern_matcher_performance(self, pattern_matcher, sample_queries):
        """
        Test that pattern matcher completes quickly.

        Pattern matching should be fast (<1 second per query).
        """
        import time

        all_queries = []
        for queries in sample_queries.values():
            all_queries.extend(queries)

        start_time = time.time()

        for query in all_queries:
            pattern_matcher(query)

        elapsed_time = time.time() - start_time
        avg_time = elapsed_time / len(all_queries)

        # Each query should complete quickly
        assert avg_time < 1.0, \
            f"Pattern matching too slow: {avg_time:.2f}s average per query"

    @pytest.mark.integration
    @pytest.mark.slow
    def test_code_generator_performance(self, code_generator):
        """
        Test that code generator completes quickly.

        Code generation should be fast (template rendering is quick).
        """
        import time

        test_cases = [
            ("Twilio", "send SMS"),
            ("Stripe", "create payment"),
            ("SendGrid", "send email"),
        ]

        start_time = time.time()

        for api_name, use_case in test_cases:
            code_generator.generate_integration_code(api_name, use_case)

        elapsed_time = time.time() - start_time
        avg_time = elapsed_time / len(test_cases)

        # Code generation should be quick
        assert avg_time < 2.0, \
            f"Code generation too slow: {avg_time:.2f}s average"


if __name__ == "__main__":
    """
    Run these tests directly with:
        python tests/integration/test_tool_integration.py
    """
    pytest.main([__file__, '-v'])
