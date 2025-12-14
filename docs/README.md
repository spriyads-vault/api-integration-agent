# Documentation

Comprehensive documentation for the API Integration Discovery Agent.

## Quick Links

- **[Getting Started](GETTING_STARTED.md)** - Setup and first run (5 minutes)
- **[Troubleshooting](TROUBLESHOOTING.md)** - Common issues and solutions
- **[Examples](../examples/README.md)** - Code examples and use cases

## Documentation Structure

```
docs/
├── README.md (this file)          # Documentation overview
├── GETTING_STARTED.md             # Quick start guide
└── TROUBLESHOOTING.md             # Common issues

Additional docs in modules:
├── src/agent/
│   ├── README.md                  # Agent architecture
│   ├── PROMPTS_GUIDE.md          # System prompts explained
│   └── CLAUDE_INTEGRATION.md      # Claude API integration
├── src/cli/
│   └── README.md                  # CLI usage
├── src/utils/
│   └── ERROR_HANDLING_GUIDE.md    # Error handling patterns
├── tests/
│   └── README.md                  # Testing guide
└── examples/
    └── README.md                  # Example scripts
```

## Documentation by Topic

### Getting Started

**New Users:**
1. Start with [GETTING_STARTED.md](GETTING_STARTED.md)
2. Run [examples/basic_usage.py](../examples/basic_usage.py)
3. Try the interactive CLI: `python agent.py`

**Setup:**
- Installation instructions
- API key configuration
- First request walkthrough
- Supported APIs overview

### Using the Agent

**Interactive CLI:**
- [src/cli/README.md](../src/cli/README.md) - CLI features and commands
- Available commands: /help, /history, /clear, /exit
- Response formatting
- Session management

**Programmatic Use:**
- [examples/basic_usage.py](../examples/basic_usage.py) - Simple requests
- [examples/multi_turn_conversation.py](../examples/multi_turn_conversation.py) - Conversations
- [examples/advanced_usage.py](../examples/advanced_usage.py) - Custom configuration

### Architecture & Design

**Agent Design:**
- [src/agent/README.md](../src/agent/README.md) - Agent architecture and ReAct pattern
- [src/agent/CLAUDE_INTEGRATION.md](../src/agent/CLAUDE_INTEGRATION.md) - Claude API integration
- [src/agent/PROMPTS_GUIDE.md](../src/agent/PROMPTS_GUIDE.md) - System prompts explained

**Components:**
- Pattern Matcher - Intent to API matching
- Doc Fetcher - Documentation retrieval
- Code Generator - Production-ready code generation

### Error Handling

**Guide:**
- [src/utils/ERROR_HANDLING_GUIDE.md](../src/utils/ERROR_HANDLING_GUIDE.md)

**Topics:**
- Custom exception hierarchy
- Retry logic with exponential backoff
- Input validation
- Error handling patterns
- Best practices

**Example:**
- [examples/error_handling_demo.py](../examples/error_handling_demo.py)

### Testing

**Guide:**
- [tests/README.md](../tests/README.md) - Complete testing guide

**Topics:**
- Running tests
- Test structure
- Fixtures
- Coverage
- Writing tests

**Run Tests:**
```bash
python run_tests.py
python run_tests.py --integration
python run_tests.py --coverage
```

### Troubleshooting

**Common Issues:**
- [TROUBLESHOOTING.md](TROUBLESHOOTING.md) - Solutions to common problems

**Topics:**
- Installation issues
- API key problems
- Import errors
- Runtime errors
- Performance issues
- CLI problems

## Learning Path

### Beginner

1. **Read:** [GETTING_STARTED.md](GETTING_STARTED.md)
2. **Run:** `python examples/basic_usage.py`
3. **Try:** `python agent.py` (interactive CLI)
4. **Explore:** Different API requests

### Intermediate

1. **Read:** [src/agent/README.md](../src/agent/README.md)
2. **Run:** `python examples/multi_turn_conversation.py`
3. **Study:** [src/agent/PROMPTS_GUIDE.md](../src/agent/PROMPTS_GUIDE.md)
4. **Experiment:** Custom configurations

### Advanced

1. **Read:** [src/agent/CLAUDE_INTEGRATION.md](../src/agent/CLAUDE_INTEGRATION.md)
2. **Read:** [src/utils/ERROR_HANDLING_GUIDE.md](../src/utils/ERROR_HANDLING_GUIDE.md)
3. **Run:** `python examples/advanced_usage.py`
4. **Study:** [tests/README.md](../tests/README.md)
5. **Build:** Your own integration

## Key Concepts

### ReAct Pattern

The agent uses the ReAct (Reasoning + Acting) pattern:

```
Loop until task complete:
  1. THINK: Analyze the situation
  2. ACT: Use a tool
  3. OBSERVE: Examine results
  4. UPDATE: Update context
```

**Learn more:** [src/agent/README.md](../src/agent/README.md)

### Tool Calling

The agent has three tools:
- **pattern_matcher**: Match user intent to APIs
- **doc_fetcher**: Retrieve API documentation
- **code_generator**: Generate production code

**Learn more:** [src/agent/CLAUDE_INTEGRATION.md](../src/agent/CLAUDE_INTEGRATION.md)

### Conversation Context

The agent maintains conversation history to handle follow-up questions:

```python
agent.process_request("I want to send SMS")
# Agent remembers we're talking about SMS
agent.process_request("How do I authenticate?")
# Agent knows to explain Twilio authentication
```

**Learn more:** [examples/multi_turn_conversation.py](../examples/multi_turn_conversation.py)

### Error Handling

Comprehensive error handling with:
- Custom exceptions
- Automatic retries
- Input validation
- User-friendly messages

**Learn more:** [src/utils/ERROR_HANDLING_GUIDE.md](../src/utils/ERROR_HANDLING_GUIDE.md)

## API Reference

### ClaudeAPIAgent

Main agent class for processing requests.

```python
from src.agent.claude_agent import ClaudeAPIAgent

# Create agent
agent = ClaudeAPIAgent(
    api_key=None,              # Or set ANTHROPIC_API_KEY env var
    model="claude-sonnet-4-5-20250929",
    max_tokens=4096,
    max_iterations=10
)

# Process request
response = agent.process_request(user_query)

# Get conversation history
history = agent.get_conversation_history()

# Clear history
agent.clear_history()
```

**Learn more:** [src/agent/CLAUDE_INTEGRATION.md](../src/agent/CLAUDE_INTEGRATION.md)

### Tools

Direct access to tools (usually agent calls these):

```python
# Pattern matcher
from src.tools.pattern_matcher import match_use_case_to_api

result = match_use_case_to_api("send SMS")
# Returns: {'success': True, 'matches': [...]}

# Code generator
from src.generators.python_generator import PythonCodeGenerator

generator = PythonCodeGenerator()
result = generator.generate_integration_code("Twilio", "send SMS")
# Returns: {'success': True, 'code': '...', 'filename': '...'}
```

### Interactive CLI

```python
from src.cli.cli import InteractiveCLI

cli = InteractiveCLI()
cli.run()  # Starts interactive loop
```

**Learn more:** [src/cli/README.md](../src/cli/README.md)

## Examples

### Basic Request

```python
from src.agent.claude_agent import ClaudeAPIAgent

agent = ClaudeAPIAgent()
response = agent.process_request("I want to send SMS")
print(response)
```

### Multi-Turn Conversation

```python
agent = ClaudeAPIAgent()

# Initial request
response1 = agent.process_request("I want to accept payments")

# Follow-up (agent has context)
response2 = agent.process_request("How do I handle webhooks?")

# Another follow-up
response3 = agent.process_request("Show me refund logic")
```

### Error Handling

```python
from src.utils.exceptions import ValidationError, APIError

try:
    response = agent.process_request(user_input)
    return {'success': True, 'data': response}
except ValidationError as e:
    return {
        'success': False,
        'error': e.message,
        'suggestion': e.suggestion
    }
except APIError as e:
    return {
        'success': False,
        'error': 'Service unavailable',
        'details': str(e)
    }
```

**More examples:** [examples/README.md](../examples/README.md)

## Supported APIs

| API | Use Cases | Docs |
|-----|-----------|------|
| **Twilio** | SMS, voice, WhatsApp | [twilio.com/docs](https://www.twilio.com/docs) |
| **Stripe** | Payments, subscriptions | [stripe.com/docs](https://stripe.com/docs) |
| **SendGrid** | Email, transactional emails | [sendgrid.com/docs](https://sendgrid.com/docs) |
| **Slack** | Messages, notifications | [api.slack.com](https://api.slack.com) |
| **GitHub** | Issues, PRs, repos | [docs.github.com](https://docs.github.com) |

**See:** `knowledge/api_registry.json` for complete API metadata

## Contributing

Want to extend the agent?

**Add a New API:**
1. Edit `knowledge/api_registry.json`
2. Add API metadata (id, name, keywords, auth, etc.)
3. Test with pattern matcher
4. Optionally add code generation template

**Add a New Tool:**
1. Create tool in `src/tools/`
2. Add tool description to `src/agent/prompts.py`
3. Register in agent's `_load_tools()`
4. Add handling in `_execute_tool()`

**Improve Documentation:**
- Add examples
- Fix typos
- Clarify confusing parts
- Add diagrams

## Resources

**External:**
- [Claude API Documentation](https://docs.anthropic.com/)
- [Tool Use Guide](https://docs.anthropic.com/claude/docs/tool-use)
- [Anthropic Cookbook](https://github.com/anthropics/anthropic-cookbook)

**Internal:**
- [Main README](../README.md)
- [Examples](../examples/)
- [Tests](../tests/)
- [Source Code](../src/)

## Getting Help

1. **Check Documentation**
   - Start with [GETTING_STARTED.md](GETTING_STARTED.md)
   - Check [TROUBLESHOOTING.md](TROUBLESHOOTING.md)

2. **Run Examples**
   - See working code in [examples/](../examples/)
   - Compare with your code

3. **Read Error Messages**
   - Most include helpful suggestions
   - Check the suggestion field

4. **Enable Debug Logging**
   ```python
   import logging
   logging.basicConfig(level=logging.DEBUG)
   ```

5. **Create Minimal Reproduction**
   - Isolate the problem
   - Share minimal code that reproduces it

## Quick Reference

**Start Agent:**
```bash
python agent.py
```

**Run Example:**
```bash
python examples/basic_usage.py
```

**Run Tests:**
```bash
python run_tests.py
```

**Check API Key:**
```bash
echo $ANTHROPIC_API_KEY
```

**Install Dependencies:**
```bash
pip install -r requirements.txt
```

---

**Happy coding!** 🚀

For questions, issues, or contributions, see the main [README](../README.md).
