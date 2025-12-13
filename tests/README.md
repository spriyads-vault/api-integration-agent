# Testing Guide

Comprehensive testing suite for the API Integration Discovery Agent.

## Overview

Our testing strategy includes:

1. **Unit Tests**: Test individual functions in isolation (future addition)
2. **Integration Tests**: Test complete workflows with real data
3. **Fixtures**: Reusable test components and mock data
4. **Test Utilities**: Helpers for validation and assertions

## Test Structure

```
tests/
├── conftest.py                          # Pytest configuration and fixtures
├── integration/                         # Integration tests
│   ├── test_tool_integration.py        # Tool functionality tests
│   ├── test_agent_workflow.py          # Agent ReAct loop tests
│   └── test_cli_integration.py         # CLI functionality tests
├── README.md                            # This file
└── run_tests.py                         # Test runner script
```

## Running Tests

### Quick Start

```bash
# Run all tests
python run_tests.py

# Run integration tests only
python run_tests.py --integration

# Run with coverage report
python run_tests.py --coverage

# Verbose output
python run_tests.py --verbose
```

### Using Pytest Directly

```bash
# Run all tests
pytest tests/ -v

# Run specific test file
pytest tests/integration/test_tool_integration.py -v

# Run specific test
pytest tests/integration/test_tool_integration.py::TestPatternMatcherIntegration::test_sms_queries_match_twilio -v

# Run tests matching pattern
pytest tests/ -k "sms" -v

# Skip slow tests
pytest tests/ -m "not slow" -v

# Show print output
pytest tests/ -s

# Stop on first failure
pytest tests/ -x

# Run with coverage
pytest tests/ --cov=src --cov-report=html
```

## Test Categories

### Integration Tests

**Location**: `tests/integration/`

These tests verify that components work correctly together with real data.

#### Tool Integration Tests

**File**: `test_tool_integration.py`

Tests for:
- Pattern matcher with real queries
- Code generator with actual API configs
- Tool chaining (pattern_matcher → code_generator)
- Error handling
- Performance

**Example tests:**
```python
test_sms_queries_match_twilio()          # Twilio matching
test_generate_twilio_sms_code()          # Code generation
test_pattern_matcher_to_code_generator_flow()  # Tool chain
```

**Run:**
```bash
pytest tests/integration/test_tool_integration.py -v
```

#### Agent Workflow Tests

**File**: `test_agent_workflow.py`

Tests for:
- Complete ReAct loop
- Tool execution sequence
- Context updates
- Conversation history
- Multi-request workflows

**Example tests:**
```python
test_complete_sms_workflow()             # Full SMS flow
test_agent_conversation_history()        # History tracking
test_claude_agent_single_tool_use()      # Claude integration (mocked)
```

**Run:**
```bash
pytest tests/integration/test_agent_workflow.py -v
```

#### CLI Integration Tests

**File**: `test_cli_integration.py`

Tests for:
- Command parsing (/help, /exit, etc.)
- Response formatting
- Session management
- Error display
- Agent integration

**Example tests:**
```python
test_help_command()                      # /help command
test_display_response_with_code()        # Code formatting
test_session_state_initialization()      # Session tracking
```

**Run:**
```bash
pytest tests/integration/test_cli_integration.py -v
```

## Fixtures

**Location**: `tests/conftest.py`

Fixtures are reusable test components provided by pytest.

### Path Fixtures

```python
project_root_path    # Project root directory
knowledge_path       # knowledge/ directory
templates_path       # templates/ directory
```

### Data Fixtures

```python
api_registry         # Loaded API registry JSON
patterns_data        # Loaded patterns JSON
sample_api_config    # Sample API (Twilio)
sample_queries       # Test queries by category
expected_api_matches # Expected results for queries
```

### Tool Fixtures

```python
pattern_matcher      # Pattern matcher function
doc_fetcher         # Doc fetcher function
code_generator      # Code generator instance
```

### Agent Fixtures

```python
base_agent                    # Rule-based agent (Step 6)
mock_claude_client           # Mocked Claude API client
claude_agent_with_mock       # Claude agent with mocked API
```

### Mock Response Fixtures

```python
mock_claude_tool_use_response    # Tool use response
mock_claude_end_turn_response    # Final response
mock_pattern_matcher_result      # Pattern matcher result
mock_doc_fetcher_result         # Doc fetcher result
mock_code_generator_result      # Code generator result
```

### Usage Example

```python
def test_with_fixtures(pattern_matcher, sample_queries, expected_api_matches):
    """Test using multiple fixtures."""
    for query in sample_queries['sms']:
        result = pattern_matcher(query)
        assert result['matches'][0]['api_id'] == expected_api_matches['sms']
```

Pytest automatically provides fixtures - just add them as function parameters!

## Test Markers

Markers categorize tests for selective running.

### Available Markers

```python
@pytest.mark.integration    # Integration test
@pytest.mark.slow          # Slow test (> 1 second)
@pytest.mark.requires_api  # Requires API key
```

### Using Markers

```bash
# Run only integration tests
pytest -m integration

# Skip slow tests
pytest -m "not slow"

# Run integration but skip slow
pytest -m "integration and not slow"
```

## Coverage Reports

### Generate Coverage

```bash
# Run tests with coverage
pytest tests/ --cov=src --cov-report=html --cov-report=term

# View HTML report
open htmlcov/index.html
```

### Coverage Goals

- **Overall**: 80%+ coverage
- **Core modules** (agent, tools): 90%+ coverage
- **CLI**: 70%+ coverage (harder to test UI code)
- **Generators**: 85%+ coverage

### Interpreting Coverage

```
Name                          Stmts   Miss  Cover
-------------------------------------------------
src/agent/claude_agent.py       200     20    90%
src/tools/pattern_matcher.py   150     10    93%
src/generators/python_gen.py   180     25    86%
-------------------------------------------------
TOTAL                           530     55    89%
```

- **Stmts**: Total lines of code
- **Miss**: Lines not executed during tests
- **Cover**: Percentage covered

## Writing Tests

### Test Naming Conventions

```python
# Test files
test_<module>_integration.py   # Integration tests
test_<module>.py               # Unit tests

# Test classes
class TestFeatureName:         # Group related tests

# Test functions
def test_specific_behavior():  # What it tests
def test_edge_case_handling(): # Edge cases
def test_error_when_invalid(): # Error conditions
```

### Test Structure: AAA Pattern

```python
def test_example():
    # ARRANGE: Set up test data
    agent = APIIntegrationAgent()
    query = "I want to send SMS"

    # ACT: Execute the code being tested
    result = agent.process_request(query)

    # ASSERT: Verify the results
    assert "Twilio" in result
    assert result is not None
```

### Good Test Practices

**DO:**
```python
✅ Test one thing per test
✅ Use descriptive names
✅ Use fixtures for setup
✅ Test both success and failure
✅ Test edge cases
✅ Keep tests independent
✅ Add comments for complex logic
```

**DON'T:**
```python
❌ Test multiple unrelated things
❌ Depend on other tests running first
❌ Use hardcoded paths
❌ Skip error cases
❌ Make tests too complex
❌ Test implementation details
```

### Example: Good Test

```python
@pytest.mark.integration
def test_pattern_matcher_identifies_sms_api(pattern_matcher):
    """
    Test that pattern matcher correctly identifies Twilio for SMS queries.

    This verifies the core functionality of matching user intent to APIs.
    """
    # Arrange
    query = "I want to send SMS messages to users"

    # Act
    result = pattern_matcher(query)

    # Assert
    assert result['success'] is True
    assert len(result['matches']) > 0

    top_match = result['matches'][0]
    assert top_match['api_id'] == 'twilio'
    assert top_match['confidence'] == 'high'
```

## Mocking

### When to Mock

**Mock external dependencies:**
- API calls (Claude API, documentation websites)
- File system operations (in some cases)
- Network requests
- Time-dependent operations

**Don't mock:**
- Our own code (defeats the purpose of integration tests)
- Simple data structures
- Pure functions

### Mock Examples

**Mock Claude API:**
```python
def test_with_mock_claude(mock_claude_client):
    # Configure mock response
    mock_claude_client.messages.create.return_value = Mock(
        stop_reason="end_turn",
        content=[Mock(type="text", text="Response")]
    )

    # Use mocked client
    # ...
```

**Mock function:**
```python
def test_with_mock_function(monkeypatch):
    def mock_fetch():
        return {"success": True, "data": "Mock data"}

    monkeypatch.setattr('src.tools.doc_fetcher.fetch_api_docs', mock_fetch)

    # Test code using mocked function
    # ...
```

## Debugging Tests

### Run Single Test

```bash
# Run specific test
pytest tests/integration/test_tool_integration.py::test_sms_queries_match_twilio -v
```

### Show Print Statements

```bash
# See print output
pytest tests/ -s
```

### Use pdb Debugger

```python
def test_example():
    result = some_function()

    # Drop into debugger
    import pdb; pdb.set_trace()

    assert result == expected
```

Run with:
```bash
pytest tests/ -s
```

### Verbose Output

```bash
# Show detailed output
pytest tests/ -vv

# Show test names as they run
pytest tests/ -v --tb=short
```

## Common Issues

### Import Errors

**Problem**: `ModuleNotFoundError: No module named 'src'`

**Solution**: Tests are run from project root. Make sure you're in the right directory:
```bash
cd /path/to/api_agent
pytest tests/
```

### Missing Dependencies

**Problem**: `No module named 'anthropic'` or `No module named 'rich'`

**Solution**: Install dependencies:
```bash
pip install -r requirements.txt
```

### API Key Errors

**Problem**: `ValueError: API key required`

**Solution**: Tests that don't need real API calls use mocks. For tests that do need API keys, they're marked with `@pytest.mark.requires_api` and can be skipped:
```bash
pytest -m "not requires_api"
```

### Test Failures

**Problem**: Test fails unexpectedly

**Debug steps:**
1. Run just that test: `pytest path/to/test.py::test_name -v`
2. Show output: `pytest path/to/test.py::test_name -s`
3. Use debugger: Add `import pdb; pdb.set_trace()` before assertion
4. Check fixtures: Verify fixture values are correct
5. Check test data: Ensure test data matches expectations

## Performance

### Slow Tests

Tests marked with `@pytest.mark.slow` take > 1 second.

Skip them for faster feedback:
```bash
pytest -m "not slow"
```

### Parallel Execution

Run tests in parallel for speed (requires pytest-xdist):
```bash
pip install pytest-xdist
pytest tests/ -n auto  # Auto-detect CPU count
pytest tests/ -n 4     # Use 4 workers
```

## Continuous Integration

### GitHub Actions Example

```yaml
name: Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest

    steps:
      - uses: actions/checkout@v2
      - uses: actions/setup-python@v2
        with:
          python-version: '3.10'

      - name: Install dependencies
        run: |
          pip install -r requirements.txt
          pip install pytest pytest-cov

      - name: Run tests
        run: |
          pytest tests/ --cov=src --cov-report=xml

      - name: Upload coverage
        uses: codecov/codecov-action@v2
```

## Test Data

### Sample Queries

Located in `conftest.py`:
```python
sample_queries = {
    'sms': ["I want to send SMS messages", ...],
    'payment': ["I need to accept payments", ...],
    'email': ["Send emails to users", ...],
    # ...
}
```

### Expected Results

```python
expected_api_matches = {
    'sms': 'twilio',
    'payment': 'stripe',
    'email': 'sendgrid',
    # ...
}
```

## Resources

- [Pytest Documentation](https://docs.pytest.org/)
- [Pytest Fixtures](https://docs.pytest.org/en/stable/fixture.html)
- [Mocking with unittest.mock](https://docs.python.org/3/library/unittest.mock.html)
- [Coverage.py](https://coverage.readthedocs.io/)

## Next Steps

**Future test additions:**
1. Unit tests for individual functions
2. Performance benchmarks
3. Load tests for CLI
4. Security tests
5. Documentation tests (doctest)

**Current Status**: Step 10 Complete ✅
- Comprehensive integration tests
- Pytest configuration
- Test fixtures and utilities
- Test runner script
- Complete documentation
