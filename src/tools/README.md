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

## Future Tools

Coming in later steps:
- `pattern_matcher.py` - Match user intent to APIs
- `code_generator.py` - Generate integration code
- `validator.py` - Validate generated code
