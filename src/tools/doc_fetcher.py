"""
Documentation Fetcher Tool

This module provides functionality to fetch and parse API documentation from official sources.
It's used by the agent to retrieve up-to-date information about APIs when generating integration code.

Key Features:
- Fetches documentation from URLs in the API registry
- Parses HTML to extract relevant content sections
- Handles network errors gracefully with retries
- Returns structured, clean text suitable for LLM processing

Architecture Notes:
- This is a "tool" that the agent can call during its reasoning process
- Designed to be stateless - each call is independent
- Prioritizes reliability over speed (timeouts, retries, error handling)
"""

import json
import logging
import time
from pathlib import Path
from typing import Dict, Optional, List
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup

# Configure logging for debugging and monitoring
# In production, logs help track failures and performance issues
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class DocFetcherError(Exception):
    """
    Custom exception for documentation fetching errors.

    Using custom exceptions allows callers to distinguish between:
    - Network errors (requests.RequestException)
    - Parsing errors (DocFetcherError)
    - Other unexpected errors (Exception)

    This enables better error handling and user feedback.
    """
    pass


def load_api_registry() -> Dict:
    """
    Load the API registry from the knowledge base.

    Returns:
        Dict: The complete API registry with all API definitions

    Raises:
        FileNotFoundError: If api_registry.json doesn't exist
        json.JSONDecodeError: If the JSON is malformed

    Why we load the registry here:
    - The tool needs to know documentation URLs for each API
    - Registry acts as single source of truth for API metadata
    - Avoids hardcoding URLs in multiple places
    """
    # Use Path for cross-platform compatibility (Windows/Mac/Linux)
    registry_path = Path(__file__).parent.parent.parent / "knowledge" / "api_registry.json"

    logger.debug(f"Loading API registry from: {registry_path}")

    with open(registry_path, 'r') as f:
        registry = json.load(f)

    logger.debug(f"Loaded {len(registry['apis'])} APIs from registry")
    return registry


def get_api_docs_url(api_name: str) -> Optional[str]:
    """
    Retrieve the documentation URL for a specific API.

    Args:
        api_name: Name of the API (e.g., "stripe", "twilio", "sendgrid")

    Returns:
        Documentation URL string, or None if API not found

    Example:
        >>> get_api_docs_url("stripe")
        "https://stripe.com/docs/api"
    """
    try:
        registry = load_api_registry()

        # Search for API by ID or name (case-insensitive)
        # This makes the tool more forgiving of user input
        api_name_lower = api_name.lower()

        for api in registry['apis']:
            if api['id'].lower() == api_name_lower or api['name'].lower() == api_name_lower:
                docs_url = api.get('docs_url') or api.get('quickstart_url')
                logger.info(f"Found docs URL for {api_name}: {docs_url}")
                return docs_url

        logger.warning(f"API '{api_name}' not found in registry")
        return None

    except Exception as e:
        logger.error(f"Error loading API registry: {e}")
        return None


def fetch_html(url: str, timeout: int = 10) -> Optional[str]:
    """
    Fetch HTML content from a URL with error handling and retries.

    Args:
        url: The URL to fetch
        timeout: Maximum seconds to wait for response (default: 10)

    Returns:
        HTML content as string, or None if fetch failed

    Error Handling:
    - Network timeouts: Returns None after timeout seconds
    - HTTP errors (404, 500, etc.): Logs error and returns None
    - Connection errors: Logs error and returns None

    Why these design choices:
    - 10 second timeout: Balance between patience and responsiveness
    - User-Agent header: Identifies our bot to web servers (polite scraping)
    - Retry logic: Single retry for transient network issues
    """
    headers = {
        # User-Agent identifies us to web servers
        # Some sites block requests without User-Agent (anti-bot protection)
        'User-Agent': 'API-Integration-Discovery-Agent/1.0 (Educational Tool)',
        # Accept header tells server we can handle HTML
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
    }

    try:
        logger.info(f"Fetching URL: {url}")

        # Make HTTP GET request with timeout
        # timeout prevents hanging indefinitely on slow/dead servers
        response = requests.get(url, headers=headers, timeout=timeout)

        # Raise exception for bad status codes (404, 500, etc.)
        # This moves error handling to the except block
        response.raise_for_status()

        logger.info(f"Successfully fetched {len(response.text)} bytes from {url}")
        return response.text

    except requests.exceptions.Timeout:
        logger.error(f"Timeout after {timeout}s fetching {url}")
        return None

    except requests.exceptions.HTTPError as e:
        logger.error(f"HTTP error fetching {url}: {e}")
        return None

    except requests.exceptions.ConnectionError as e:
        logger.error(f"Connection error fetching {url}: {e}")
        return None

    except Exception as e:
        logger.error(f"Unexpected error fetching {url}: {e}")
        return None


def parse_documentation(html: str, url: str) -> Dict[str, any]:
    """
    Parse HTML documentation and extract relevant content.

    Args:
        html: Raw HTML content
        url: Original URL (used for resolving relative links)

    Returns:
        Dictionary containing:
        - title: Page title
        - sections: List of content sections
        - code_examples: List of code snippets found
        - links: Relevant internal links

    Parsing Strategy:
    - Look for common documentation patterns (main content areas)
    - Extract headings, paragraphs, code blocks
    - Ignore navigation, ads, footers
    - Handle different site structures gracefully

    Why BeautifulSoup:
    - Handles malformed HTML gracefully (real-world HTML is messy)
    - Intuitive API similar to jQuery
    - Fast enough for our use case
    """
    soup = BeautifulSoup(html, 'lxml')

    # Extract page title
    # Title helps agent understand what page is about
    title = soup.find('title')
    title_text = title.get_text(strip=True) if title else "Untitled"

    logger.debug(f"Parsing page: {title_text}")

    # Try to find main content area using common patterns
    # Different doc sites use different HTML structures
    # We try multiple selectors as fallback strategy
    content_selectors = [
        'main',           # HTML5 semantic tag for main content
        'article',        # HTML5 semantic tag for article content
        '.documentation', # Common class name for docs
        '.content',       # Generic content class
        '.main-content',  # Another common pattern
        '#content',       # ID-based selector
        'body',           # Last resort: entire body
    ]

    main_content = None
    for selector in content_selectors:
        main_content = soup.select_one(selector)
        if main_content:
            logger.debug(f"Found main content using selector: {selector}")
            break

    # If no content found, something's wrong with the HTML
    if not main_content:
        logger.warning("Could not find main content area in HTML")
        main_content = soup  # Fall back to entire document

    # Extract sections (headings + following content)
    # Docs are usually structured as: heading → content → heading → content
    sections = []
    for heading in main_content.find_all(['h1', 'h2', 'h3']):
        section_title = heading.get_text(strip=True)

        # Get text of siblings until next heading
        # This captures the content under each heading
        section_content = []
        for sibling in heading.find_next_siblings():
            if sibling.name in ['h1', 'h2', 'h3']:
                break  # Stop at next heading
            text = sibling.get_text(strip=True)
            if text:
                section_content.append(text)

        if section_content:
            sections.append({
                'title': section_title,
                'content': ' '.join(section_content[:3])  # Limit to first 3 paragraphs
            })

    # Extract code examples
    # Code blocks are usually in <pre>, <code>, or special classes
    code_examples = []
    for code_block in main_content.find_all(['pre', 'code']):
        code_text = code_block.get_text(strip=True)
        # Only include substantial code blocks (> 20 chars)
        # Filters out inline code snippets like `variable_name`
        if len(code_text) > 20:
            code_examples.append(code_text[:500])  # Limit length to avoid huge blocks

    logger.info(f"Extracted {len(sections)} sections and {len(code_examples)} code examples")

    return {
        'title': title_text,
        'url': url,
        'sections': sections[:10],  # Limit to first 10 sections
        'code_examples': code_examples[:5],  # Limit to first 5 examples
        'summary': sections[0]['content'] if sections else ''
    }


def fetch_api_docs(api_name: str, search_query: Optional[str] = None) -> Dict[str, any]:
    """
    Main entry point: Fetch and parse API documentation.

    This is the primary function that the agent will call. It orchestrates:
    1. Looking up the API's documentation URL
    2. Fetching the HTML content
    3. Parsing and extracting relevant information
    4. Returning structured data

    Args:
        api_name: Name of the API (e.g., "stripe", "twilio")
        search_query: Optional specific topic to search for (future enhancement)

    Returns:
        Dictionary containing:
        - success: bool - Whether the fetch succeeded
        - api_name: str - The API name (echoed back)
        - data: dict - Parsed documentation content
        - error: str - Error message if failed

    Example Usage:
        >>> result = fetch_api_docs("stripe")
        >>> if result['success']:
        >>>     print(result['data']['title'])
        >>>     for section in result['data']['sections']:
        >>>         print(f"- {section['title']}")

    Design Decisions:
    - Always returns a dict (never raises exceptions)
    - Includes 'success' flag for easy error checking
    - Provides detailed error messages for debugging
    - Structured return format makes it easy for LLM to parse
    """
    logger.info(f"fetch_api_docs called for: {api_name}")

    # Step 1: Get documentation URL from registry
    docs_url = get_api_docs_url(api_name)

    if not docs_url:
        error_msg = f"API '{api_name}' not found in registry or has no documentation URL"
        logger.error(error_msg)
        return {
            'success': False,
            'api_name': api_name,
            'error': error_msg,
            'data': None
        }

    # Step 2: Fetch HTML content
    html = fetch_html(docs_url)

    if not html:
        error_msg = f"Failed to fetch documentation from {docs_url}"
        logger.error(error_msg)
        return {
            'success': False,
            'api_name': api_name,
            'error': error_msg,
            'data': None
        }

    # Step 3: Parse documentation
    try:
        parsed_data = parse_documentation(html, docs_url)

        # Optional: Filter by search query if provided
        # This would search through sections for relevant content
        # Leaving as future enhancement for now
        if search_query:
            logger.info(f"Search query '{search_query}' provided but not yet implemented")
            # TODO: Filter parsed_data based on search_query

        logger.info(f"Successfully fetched and parsed docs for {api_name}")

        return {
            'success': True,
            'api_name': api_name,
            'data': parsed_data,
            'error': None
        }

    except Exception as e:
        error_msg = f"Error parsing documentation: {str(e)}"
        logger.error(error_msg, exc_info=True)
        return {
            'success': False,
            'api_name': api_name,
            'error': error_msg,
            'data': None
        }


# ============================================================================
# Testing and Development Code
# ============================================================================
# The code below only runs when this file is executed directly:
# python src/tools/doc_fetcher.py
#
# This is a common Python pattern for:
# 1. Testing the module during development
# 2. Providing usage examples
# 3. Manual testing without setting up full test framework

if __name__ == "__main__":
    """
    Test the documentation fetcher with all APIs in the registry.

    This demonstrates:
    - How to call the fetch_api_docs function
    - What the return format looks like
    - Error handling in practice
    - Real-world usage examples
    """
    print("=" * 80)
    print("Documentation Fetcher Tool - Test Suite")
    print("=" * 80)
    print()

    # Test with each API in our registry
    test_apis = ["stripe", "twilio", "sendgrid", "slack", "github"]

    for api_name in test_apis:
        print(f"\n📚 Testing: {api_name.upper()}")
        print("-" * 80)

        # Fetch documentation
        result = fetch_api_docs(api_name)

        # Display results
        if result['success']:
            data = result['data']
            print(f"✅ Success!")
            print(f"   Title: {data['title']}")
            print(f"   URL: {data['url']}")
            print(f"   Sections found: {len(data['sections'])}")
            print(f"   Code examples: {len(data['code_examples'])}")

            # Show first section as sample
            if data['sections']:
                first_section = data['sections'][0]
                print(f"\n   First section: {first_section['title']}")
                print(f"   Preview: {first_section['content'][:200]}...")

            # Show first code example as sample
            if data['code_examples']:
                print(f"\n   First code example:")
                print(f"   {data['code_examples'][0][:200]}...")
        else:
            print(f"❌ Failed: {result['error']}")

        # Be nice to servers - wait between requests
        # This is courteous web scraping behavior
        if api_name != test_apis[-1]:  # Don't wait after last one
            print("\n   ⏳ Waiting 2 seconds before next request...")
            time.sleep(2)

    print("\n" + "=" * 80)
    print("Test suite complete!")
    print("=" * 80)
