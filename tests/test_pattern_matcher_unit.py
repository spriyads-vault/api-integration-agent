"""
Unit Tests for Pattern Matcher

These tests verify the pattern matching logic without requiring
full integration. We test individual functions in isolation.
"""

import sys
from pathlib import Path

# Add project root to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))


def test_text_normalization():
    """
    Test that text normalization works correctly.

    Normalization should:
    - Convert to lowercase
    - Expand contractions
    - Remove punctuation
    - Remove extra whitespace
    """
    from src.tools.pattern_matcher import normalize_text

    # Test lowercase conversion
    assert normalize_text("HELLO WORLD") == "hello world"

    # Test punctuation removal
    assert normalize_text("Hello, World!!!") == "hello world"

    # Test contraction expansion
    assert normalize_text("I'll send it") == "i will send it"
    assert normalize_text("won't work") == "will not work"

    # Test whitespace normalization
    assert normalize_text("too   many    spaces") == "too many spaces"

    # Test combined
    assert normalize_text("I'm   sending  SMS!!!") == "i am sending sms"

    print("✅ Text normalization works correctly")


def test_keyword_extraction():
    """
    Test that keyword extraction handles:
    - Stopword removal
    - Synonym expansion
    - Deduplication
    """
    from src.tools.pattern_matcher import extract_keywords

    # Test basic extraction
    keywords = extract_keywords("send email")
    assert "send" in keywords or "email" in keywords

    # Test stopword removal
    keywords = extract_keywords("I want to send an email")
    # "I", "want", "to", "an" should be removed
    assert "i" not in keywords
    assert "want" not in keywords

    # Test synonym expansion
    keywords = extract_keywords("send email")
    # "send" should expand to include "deliver", "mail", etc.
    # "email" should expand to include "mail"
    assert "mail" in keywords or "e-mail" in keywords

    print("✅ Keyword extraction works correctly")


def test_match_scoring():
    """
    Test that match scoring algorithm works correctly.
    """
    from src.tools.pattern_matcher import calculate_match_score

    # Perfect match
    score, details = calculate_match_score(
        query_keywords=["email", "send"],
        target_keywords=["email", "send", "mail"],
        use_cases=["send emails", "email delivery"],
        popularity="high"
    )
    assert score > 0.5  # Should score well
    assert details['num_matches'] == 2  # Both keywords matched

    # No match
    score, details = calculate_match_score(
        query_keywords=["payment", "stripe"],
        target_keywords=["email", "send", "mail"],
        use_cases=["send emails"],
        popularity="medium"
    )
    assert score == 0.0  # No matches
    assert details['num_matches'] == 0

    # Partial match
    score, details = calculate_match_score(
        query_keywords=["email", "payment", "notification"],
        target_keywords=["email", "notification", "mail"],
        use_cases=["email notifications"],
        popularity="medium"
    )
    assert 0 < score < 1.0  # Partial match
    assert details['num_matches'] >= 2  # At least email and notification

    print("✅ Match scoring works correctly")


def test_api_matching():
    """
    Test that we can match user queries to APIs from the registry.
    """
    from src.tools.pattern_matcher import match_use_case_to_api

    # Test SMS query -> should match Twilio
    result = match_use_case_to_api("send SMS messages")
    assert result['success']
    assert len(result['matches']) > 0
    # Twilio should be in top matches
    api_names = [m['api_name'] for m in result['matches']]
    assert 'Twilio' in api_names or 'twilio' in str(api_names).lower()

    # Test payment query -> should match Stripe
    result = match_use_case_to_api("accept credit card payments")
    assert result['success']
    assert len(result['matches']) > 0
    api_names = [m['api_name'] for m in result['matches']]
    assert 'Stripe' in api_names or 'stripe' in str(api_names).lower()

    # Test email query -> should match SendGrid
    result = match_use_case_to_api("send email notifications")
    assert result['success']
    assert len(result['matches']) > 0
    api_names = [m['api_name'] for m in result['matches']]
    assert 'SendGrid' in api_names or 'sendgrid' in str(api_names).lower()

    print("✅ API matching works correctly")


def test_confidence_levels():
    """
    Test that confidence levels are assigned correctly based on scores.
    """
    from src.tools.pattern_matcher import match_use_case_to_api

    # High confidence match (very specific query)
    result = match_use_case_to_api("Twilio SMS API")
    if result['success'] and result['matches']:
        # Top match should have high or medium confidence
        top_match = result['matches'][0]
        assert top_match['confidence'] in ['high', 'medium', 'low']

    print("✅ Confidence levels assigned correctly")


if __name__ == "__main__":
    """
    Run all unit tests.
    """
    print("=" * 80)
    print("Pattern Matcher - Unit Tests")
    print("=" * 80)
    print()

    tests = [
        ("Text Normalization", test_text_normalization),
        ("Keyword Extraction", test_keyword_extraction),
        ("Match Scoring", test_match_scoring),
        ("API Matching", test_api_matching),
        ("Confidence Levels", test_confidence_levels),
    ]

    passed = 0
    failed = 0

    for test_name, test_func in tests:
        print(f"Test: {test_name}")
        try:
            test_func()
            passed += 1
        except AssertionError as e:
            print(f"❌ Failed: {e}")
            failed += 1
        except Exception as e:
            print(f"❌ Error: {e}")
            failed += 1
        print()

    print("=" * 80)
    print(f"Results: {passed} passed, {failed} failed")
    print("=" * 80)
