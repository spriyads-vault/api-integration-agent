# Agent Tools

This directory contains tools that the agent can use during its reasoning process.

## What is a Tool?

In agent architecture, a **tool** is a function that extends the agent's capabilities:

```
Agent (LLM) → Decides it needs information → Calls Tool → Receives result → Continues
```

## Available Tools

### 1. `doc_fetcher.py` - Documentation Fetcher

**Purpose**: Fetch and parse API documentation from official sources

**Main Function**: `fetch_api_docs(api_name, search_query=None)`

**Usage**:
```python
from src.tools.doc_fetcher import fetch_api_docs

result = fetch_api_docs("stripe")
if result['success']:
    print(result['data']['title'])
    for section in result['data']['sections']:
        print(f"- {section['title']}")
```

**Returns**:
- `success`: Boolean indicating if fetch succeeded
- `api_name`: Echo of the requested API
- `data`: Parsed documentation (title, sections, code examples)
- `error`: Error message if failed

**Error Handling**:
- Network timeouts → Returns error message
- API not found → Returns error message
- Parse failures → Returns partial data
- **Never raises exceptions** - always returns structured response

## Tool Design Principles

1. **Stateless**: Each tool call is independent
2. **Defensive**: Handle all errors gracefully
3. **Structured Output**: Return consistent dictionary format
4. **Logged**: All operations are logged for debugging
5. **Testable**: Can be tested in isolation

### 2. `pattern_matcher.py` - Intent Matching and API Recommendation

**Purpose**: Match user's natural language queries to appropriate APIs

**Main Function**: `match_use_case_to_api(user_query, min_score=0.2, max_results=5)`

**Usage**:
```python
from src.tools.pattern_matcher import match_use_case_to_api

result = match_use_case_to_api("I want to send SMS messages")
if result['success']:
    for match in result['matches']:
        print(f"{match['api_name']}: {match['score']} - {match['reason']}")
```

**Returns**:
- `success`: Boolean indicating if matching succeeded
- `query`: Original user query
- `keywords`: Extracted keywords from query
- `matches`: List of matching APIs with scores and confidence levels

**How It Works**:
1. Normalizes user input (lowercase, remove punctuation)
2. Extracts keywords and expands synonyms
3. Compares against API keywords from registry
4. Scores each API based on keyword overlap
5. Returns ranked list of matches

**Scoring Algorithm**:
- Base score: (matching keywords) / (total query keywords)
- Exact match boost: +0.1 per exact match
- Use case boost: +0.15 if keywords appear in use case descriptions
- Popularity weight: 1.2x for very popular APIs
- Final score capped at 1.0

**Error Handling**:
- Returns empty matches if no keywords extracted
- Returns error message if knowledge base unavailable
- **Never raises exceptions** - always returns structured response

## Future Tools

Coming in later steps:
- `validator.py` - Validate generated code
