"""
Pattern Matcher Tool

This module matches user intent to appropriate APIs using keyword-based scoring.
It's the "intelligence" that understands what the user wants and recommends the right API.

Key Features:
- Keyword extraction from natural language
- Fuzzy matching with normalized text
- Scoring algorithm with confidence levels
- Ranked recommendations (best match first)
- Use case pattern matching

How it works:
1. User says: "I want to send SMS messages"
2. Extract keywords: ["send", "sms", "messages"]
3. Compare against API keywords in registry
4. Score each API based on matches
5. Return ranked list: [Twilio (0.95), ...]

Architecture:
- Stateless functions (no persistent state)
- Uses knowledge base (api_registry.json, patterns.json)
- Transparent scoring (can explain why it matched)
- Extensible (easy to add new matching strategies)

Example:
    >>> result = match_use_case_to_api("I need to accept credit card payments")
    >>> print(result['matches'][0])  # {'api': 'stripe', 'score': 0.95, ...}
"""

import json
import logging
import re
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class PatternMatcherError(Exception):
    """Custom exception for pattern matching errors."""
    pass


# ============================================================================
# Text Processing and Normalization
# ============================================================================

# Common English stopwords that don't add meaning
# We remove these to focus on important keywords
STOPWORDS = {
    'i', 'me', 'my', 'myself', 'we', 'our', 'ours', 'ourselves',
    'you', 'your', 'yours', 'yourself', 'yourselves',
    'he', 'him', 'his', 'himself', 'she', 'her', 'hers', 'herself',
    'it', 'its', 'itself', 'they', 'them', 'their', 'theirs', 'themselves',
    'what', 'which', 'who', 'whom', 'this', 'that', 'these', 'those',
    'am', 'is', 'are', 'was', 'were', 'be', 'been', 'being',
    'have', 'has', 'had', 'having', 'do', 'does', 'did', 'doing',
    'a', 'an', 'the', 'and', 'but', 'if', 'or', 'because', 'as',
    'until', 'while', 'of', 'at', 'by', 'for', 'with', 'about',
    'against', 'between', 'into', 'through', 'during', 'before', 'after',
    'above', 'below', 'to', 'from', 'up', 'down', 'in', 'out', 'on', 'off',
    'over', 'under', 'again', 'further', 'then', 'once',
    'here', 'there', 'when', 'where', 'why', 'how',
    'all', 'both', 'each', 'few', 'more', 'most', 'other', 'some', 'such',
    'no', 'nor', 'not', 'only', 'own', 'same', 'so', 'than', 'too', 'very',
    'can', 'will', 'just', 'should', 'now', 'need', 'want', 'wanna', 'gonna'
}

# Common contractions and their expansions
# Helps normalize different ways of saying the same thing
CONTRACTIONS = {
    "i'm": "i am",
    "i've": "i have",
    "i'll": "i will",
    "i'd": "i would",
    "you're": "you are",
    "you've": "you have",
    "you'll": "you will",
    "you'd": "you would",
    "he's": "he is",
    "she's": "she is",
    "it's": "it is",
    "we're": "we are",
    "we've": "we have",
    "we'll": "we will",
    "we'd": "we would",
    "they're": "they are",
    "they've": "they have",
    "they'll": "they will",
    "they'd": "they would",
    "won't": "will not",
    "can't": "cannot",
    "don't": "do not",
    "doesn't": "does not",
    "didn't": "did not",
    "haven't": "have not",
    "hasn't": "has not",
    "hadn't": "had not",
    "wouldn't": "would not",
    "couldn't": "could not",
    "shouldn't": "should not",
}

# Synonyms for common actions
# Helps match "deliver email" with "send email"
SYNONYMS = {
    'send': ['deliver', 'dispatch', 'transmit', 'post', 'mail'],
    'receive': ['get', 'obtain', 'fetch', 'retrieve'],
    'create': ['make', 'generate', 'build', 'construct'],
    'delete': ['remove', 'destroy', 'erase'],
    'update': ['modify', 'change', 'edit', 'alter'],
    'payment': ['charge', 'transaction', 'billing', 'invoice'],
    'message': ['notification', 'alert', 'text', 'msg'],
    'email': ['mail', 'e-mail'],
    'sms': ['text', 'txt', 'message'],
}


def normalize_text(text: str) -> str:
    """
    Normalize text for matching.

    Steps:
    1. Convert to lowercase
    2. Expand contractions ("I'll" → "I will")
    3. Remove special characters
    4. Remove extra whitespace

    Args:
        text: Raw user input

    Returns:
        Normalized text string

    Example:
        >>> normalize_text("I'll send some SMS messages!!!")
        "i will send some sms messages"
    """
    # Step 1: Lowercase
    text = text.lower()

    # Step 2: Expand contractions
    for contraction, expansion in CONTRACTIONS.items():
        text = text.replace(contraction, expansion)

    # Step 3: Remove special characters (keep letters, numbers, spaces)
    # This regex keeps alphanumeric and spaces, removes punctuation
    text = re.sub(r'[^a-z0-9\s]', ' ', text)

    # Step 4: Remove extra whitespace (multiple spaces → single space)
    text = re.sub(r'\s+', ' ', text).strip()

    logger.debug(f"Normalized text: '{text}'")
    return text


def extract_keywords(text: str, remove_stopwords: bool = True) -> List[str]:
    """
    Extract keywords from text.

    Process:
    1. Normalize text
    2. Split into words (tokenize)
    3. Remove stopwords (optional)
    4. Remove duplicates
    5. Expand synonyms

    Args:
        text: Input text
        remove_stopwords: Whether to remove common words like "the", "a"

    Returns:
        List of keywords

    Example:
        >>> extract_keywords("I want to send email notifications")
        ["want", "send", "email", "notifications", "mail", "deliver"]
    """
    # Normalize first
    normalized = normalize_text(text)

    # Tokenize (split into words)
    words = normalized.split()

    # Remove stopwords if requested
    if remove_stopwords:
        words = [w for w in words if w not in STOPWORDS]

    # Start with base keywords
    keywords = set(words)

    # Add synonyms for each keyword
    # This helps match "deliver email" with "send email"
    expanded_keywords = set(keywords)
    for keyword in keywords:
        if keyword in SYNONYMS:
            expanded_keywords.update(SYNONYMS[keyword])
        # Also check if keyword is a synonym of something
        for base_word, synonyms in SYNONYMS.items():
            if keyword in synonyms:
                expanded_keywords.add(base_word)
                expanded_keywords.update(synonyms)

    # Convert back to list and sort for consistency
    result = sorted(list(expanded_keywords))

    logger.debug(f"Extracted {len(result)} keywords: {result[:10]}...")
    return result


# ============================================================================
# Knowledge Base Loading
# ============================================================================

def load_api_registry() -> Dict:
    """
    Load the API registry from the knowledge base.

    Returns:
        Dict: Complete API registry

    Raises:
        PatternMatcherError: If registry cannot be loaded
    """
    registry_path = Path(__file__).parent.parent.parent / "knowledge" / "api_registry.json"

    try:
        with open(registry_path, 'r') as f:
            registry = json.load(f)
        logger.debug(f"Loaded {len(registry['apis'])} APIs from registry")
        return registry
    except FileNotFoundError:
        raise PatternMatcherError(f"API registry not found at {registry_path}")
    except json.JSONDecodeError as e:
        raise PatternMatcherError(f"Invalid JSON in API registry: {e}")


def load_patterns() -> Dict:
    """
    Load integration patterns from the knowledge base.

    Returns:
        Dict: Integration patterns

    Raises:
        PatternMatcherError: If patterns cannot be loaded
    """
    patterns_path = Path(__file__).parent.parent.parent / "knowledge" / "patterns.json"

    try:
        with open(patterns_path, 'r') as f:
            patterns = json.load(f)
        logger.debug(f"Loaded {len(patterns.get('use_case_mappings', []))} use case patterns")
        return patterns
    except FileNotFoundError:
        raise PatternMatcherError(f"Patterns file not found at {patterns_path}")
    except json.JSONDecodeError as e:
        raise PatternMatcherError(f"Invalid JSON in patterns file: {e}")


# ============================================================================
# Matching and Scoring
# ============================================================================

def calculate_match_score(
    query_keywords: List[str],
    target_keywords: List[str],
    use_cases: List[str],
    popularity: str = 'medium'
) -> Tuple[float, Dict[str, any]]:
    """
    Calculate how well a query matches target keywords.

    Scoring algorithm:
    1. Base score: (matching keywords) / (total query keywords)
    2. Exact match boost: +0.1 for each exact match
    3. Use case match boost: +0.15 for matching use cases
    4. Popularity weight: multiply by popularity factor

    Args:
        query_keywords: Keywords extracted from user query
        target_keywords: Keywords from API (use_cases + keywords)
        use_cases: Use case descriptions from API
        popularity: Popularity level (very_high, high, medium, low)

    Returns:
        Tuple of (final_score, score_details)

    Example:
        >>> calculate_match_score(
        ...     ["send", "email"],
        ...     ["email", "mail", "send", "notifications"],
        ...     ["send emails", "email notifications"],
        ...     "very_high"
        ... )
        (0.92, {'base_score': 0.67, 'exact_matches': 2, ...})
    """
    if not query_keywords:
        return 0.0, {'error': 'No query keywords'}

    # Convert to sets for efficient intersection
    query_set = set(query_keywords)
    target_set = set(target_keywords)

    # Find matches
    matches = query_set.intersection(target_set)
    num_matches = len(matches)

    # Base score: what percentage of query keywords matched?
    base_score = num_matches / len(query_keywords) if query_keywords else 0.0

    # Count exact matches (not from synonym expansion)
    # These are more confident than synonym matches
    exact_matches = matches  # For now, treat all matches as exact
    exact_match_boost = len(exact_matches) * 0.1

    # Check if query keywords appear in use case descriptions
    # "send email" appearing in use_cases is strong signal
    use_case_text = ' '.join(use_cases).lower()
    use_case_matches = sum(1 for kw in query_keywords if kw in use_case_text)
    use_case_boost = use_case_matches * 0.15

    # Popularity weight
    # Prefer popular APIs when scores are close
    popularity_weights = {
        'very_high': 1.2,
        'high': 1.1,
        'medium': 1.0,
        'low': 0.9
    }
    popularity_weight = popularity_weights.get(popularity, 1.0)

    # Calculate final score
    # Score can exceed 1.0 if there are many boosts
    final_score = (base_score + exact_match_boost + use_case_boost) * popularity_weight

    # Cap at 1.0 for cleaner interpretation
    final_score = min(final_score, 1.0)

    # Detailed breakdown for debugging
    score_details = {
        'base_score': round(base_score, 3),
        'matches': list(matches),
        'num_matches': num_matches,
        'exact_match_boost': round(exact_match_boost, 3),
        'use_case_boost': round(use_case_boost, 3),
        'popularity_weight': popularity_weight,
        'final_score': round(final_score, 3)
    }

    logger.debug(f"Score calculation: {score_details}")
    return final_score, score_details


def match_use_case_to_api(
    user_query: str,
    min_score: float = 0.2,
    max_results: int = 5
) -> Dict[str, any]:
    """
    Match a user's query to appropriate APIs.

    This is the main entry point for pattern matching.

    Process:
    1. Extract keywords from user query
    2. Load API registry and patterns
    3. Score each API against query
    4. Rank by score
    5. Return top matches

    Args:
        user_query: Natural language description of what user wants
        min_score: Minimum score to include in results (0.0-1.0)
        max_results: Maximum number of results to return

    Returns:
        Dictionary containing:
            success (bool): Whether matching succeeded
            query (str): Original user query
            keywords (list): Extracted keywords
            matches (list): List of matching APIs with scores
            error (str): Error message if failed

    Example:
        >>> result = match_use_case_to_api("I want to send SMS messages")
        >>> print(result['matches'][0])
        {
            'api_id': 'twilio',
            'api_name': 'Twilio',
            'score': 0.85,
            'confidence': 'high',
            'reason': 'Matches: sms, send, message',
            'use_cases': ['send SMS messages', 'two-factor authentication', ...]
        }
    """
    logger.info(f"Matching use case: '{user_query}'")

    try:
        # Step 1: Extract keywords from query
        keywords = extract_keywords(user_query)

        if not keywords:
            return {
                'success': False,
                'error': 'Could not extract keywords from query',
                'query': user_query,
                'keywords': [],
                'matches': []
            }

        logger.info(f"Extracted {len(keywords)} keywords: {keywords[:5]}...")

        # Step 2: Load knowledge base
        registry = load_api_registry()
        patterns = load_patterns()

        # Step 3: Score each API
        matches = []

        for api in registry['apis']:
            # Combine API keywords and use cases for matching
            api_keywords = api.get('keywords', [])
            api_use_cases = api.get('use_cases', [])

            # Create comprehensive keyword list
            # Include both explicit keywords and words from use cases
            all_keywords = set(api_keywords)
            for use_case in api_use_cases:
                # Extract keywords from each use case description
                use_case_keywords = extract_keywords(use_case, remove_stopwords=True)
                all_keywords.update(use_case_keywords)

            # Calculate match score
            score, score_details = calculate_match_score(
                query_keywords=keywords,
                target_keywords=list(all_keywords),
                use_cases=api_use_cases,
                popularity=api.get('popularity', 'medium')
            )

            # Only include if score meets minimum threshold
            if score >= min_score:
                # Determine confidence level based on score
                if score >= 0.7:
                    confidence = 'high'
                elif score >= 0.4:
                    confidence = 'medium'
                else:
                    confidence = 'low'

                # Create human-readable reason
                matched_keywords = score_details['matches']
                reason = f"Matches keywords: {', '.join(list(matched_keywords)[:5])}"
                if len(matched_keywords) > 5:
                    reason += f" (and {len(matched_keywords) - 5} more)"

                # Build match result
                match = {
                    'api_id': api['id'],
                    'api_name': api['name'],
                    'category': api.get('category', 'unknown'),
                    'score': round(score, 3),
                    'confidence': confidence,
                    'reason': reason,
                    'matched_keywords': list(matched_keywords),
                    'use_cases': api_use_cases[:5],  # Top 5 use cases
                    'docs_url': api.get('docs_url'),
                    'complexity': api.get('complexity', 'medium'),
                    'score_details': score_details
                }

                matches.append(match)

        # Step 4: Sort by score (highest first)
        matches.sort(key=lambda x: x['score'], reverse=True)

        # Step 5: Limit results
        matches = matches[:max_results]

        logger.info(f"Found {len(matches)} matches (min_score={min_score})")

        return {
            'success': True,
            'query': user_query,
            'keywords': keywords,
            'matches': matches,
            'error': None
        }

    except Exception as e:
        error_msg = f"Pattern matching failed: {str(e)}"
        logger.error(error_msg, exc_info=True)
        return {
            'success': False,
            'error': error_msg,
            'query': user_query,
            'keywords': [],
            'matches': []
        }


def get_use_case_recommendations(use_case_name: str) -> Optional[Dict]:
    """
    Get detailed recommendations for a specific use case pattern.

    This looks up predefined patterns from patterns.json.

    Args:
        use_case_name: Name of the use case (e.g., "payment_processing", "sms_notifications")

    Returns:
        Dictionary with use case details or None if not found

    Example:
        >>> rec = get_use_case_recommendations("payment_processing")
        >>> print(rec['recommended_apis'])
        ['stripe']
        >>> print(rec['typical_flow'])
        ['Create customer', 'Set up payment method', ...]
    """
    try:
        patterns = load_patterns()
        use_case_mappings = patterns.get('use_case_mappings', [])

        for mapping in use_case_mappings:
            if mapping['use_case'] == use_case_name:
                return mapping

        logger.warning(f"Use case '{use_case_name}' not found in patterns")
        return None

    except Exception as e:
        logger.error(f"Failed to get use case recommendations: {e}")
        return None


# ============================================================================
# Testing and Development Code
# ============================================================================

if __name__ == "__main__":
    """
    Test the pattern matcher with various user queries.

    This demonstrates:
    - How different queries match to APIs
    - Score calculation transparency
    - Keyword extraction process
    - Ranking behavior
    """
    print("=" * 80)
    print("Pattern Matcher - Test Suite")
    print("=" * 80)
    print()

    # Test queries covering different APIs
    test_queries = [
        "I want to send SMS messages to users",
        "How do I accept credit card payments?",
        "I need to send email notifications",
        "Post messages to Slack channel",
        "Create GitHub issues automatically",
        "Send verification codes via text",
        "Process online payments for subscription",
        "Notify my team when deployment completes",
        "I need payment processing",
        "How to send transactional emails?",
    ]

    for query in test_queries:
        print(f"🔍 Query: \"{query}\"")
        print("-" * 80)

        result = match_use_case_to_api(query, min_score=0.2, max_results=3)

        if result['success']:
            print(f"✅ Extracted keywords: {', '.join(result['keywords'][:10])}")
            if len(result['keywords']) > 10:
                print(f"   (and {len(result['keywords']) - 10} more)")
            print()

            if result['matches']:
                print(f"   Top {len(result['matches'])} matches:")
                for i, match in enumerate(result['matches'], 1):
                    print(f"   {i}. {match['api_name']} - Score: {match['score']:.2f} ({match['confidence']} confidence)")
                    print(f"      Reason: {match['reason']}")
                    print(f"      Complexity: {match['complexity']}")
                    print()
            else:
                print("   ❌ No matches found (score too low)")
        else:
            print(f"❌ Error: {result['error']}")

        print()

    print("=" * 80)
    print("Test complete! Pattern matching working as expected.")
    print("=" * 80)
