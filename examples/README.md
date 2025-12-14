# Examples

This directory contains example scripts demonstrating how to use the API Integration Agent.

## Quick Start

1. Set your API key:
```bash
export ANTHROPIC_API_KEY=your-api-key-here
```

2. Run any example:
```bash
python examples/basic_usage.py
python examples/multi_turn_conversation.py
python examples/advanced_usage.py
```

## Available Examples

### 1. basic_usage.py

**What it shows:**
- Simplest way to use the agent
- Creating an agent instance
- Sending a request
- Displaying the response

**Run:**
```bash
python examples/basic_usage.py
```

**Output:**
- Demonstrates complete SMS integration request
- Shows how agent matches query → finds API → generates code

**Best for:** First-time users getting started

---

### 2. multi_turn_conversation.py

**What it shows:**
- Multi-turn conversations with context preservation
- Follow-up questions
- Conversation history tracking
- Natural dialogue flow

**Run:**
```bash
python examples/multi_turn_conversation.py
```

**Output:**
- Shows 4-turn conversation about SMS integration
- Demonstrates how agent remembers context
- Displays conversation history

**Best for:** Understanding conversational capabilities

---

### 3. advanced_usage.py

**What it shows:**
- Custom agent configuration (model, tokens, iterations)
- Multiple different API requests
- Conversation history management
- Accessing agent internals
- Direct tool usage

**Run:**
```bash
python examples/advanced_usage.py
```

**Output:**
- Custom configuration options
- Programmatic access to tools
- History management
- Multiple request types

**Best for:** Advanced integrations and custom applications

---

### 4. error_handling_demo.py

**What it shows:**
- Input validation errors
- API initialization errors
- Graceful error handling
- Structured error responses
- Best practices

**Run:**
```bash
python examples/error_handling_demo.py
```

**Output:**
- Demonstrates various error scenarios
- Shows error handling patterns
- Displays error response structures

**Best for:** Understanding error handling and building robust applications

---

## Example Outputs

### Basic Usage

```
API Integration Agent - Basic Usage Example
======================================================================

Creating agent...
✅ Agent created successfully

Sending request: 'I want to send SMS messages to users'
----------------------------------------------------------------------

Agent Response:
----------------------------------------------------------------------
I recommend using Twilio for SMS messaging.

Here's production-ready Python code:

```python
import os
from twilio.rest import Client

def send_sms(to: str, message: str):
    client = Client(
        os.getenv("TWILIO_ACCOUNT_SID"),
        os.getenv("TWILIO_AUTH_TOKEN")
    )

    result = client.messages.create(
        to=to,
        from_=os.getenv("TWILIO_PHONE_NUMBER"),
        body=message
    )

    return {"success": True, "sid": result.sid}
```

To use this:
1. Sign up at https://www.twilio.com/
2. Set environment variables (TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, TWILIO_PHONE_NUMBER)
3. Run the code!
```

### Multi-Turn Conversation

```
======================================================================
Turn 1
======================================================================

👤 You: I want to send SMS messages to users
----------------------------------------------------------------------

🤖 Agent:
I recommend Twilio for SMS messaging...

======================================================================
Turn 2
======================================================================

👤 You: How do I authenticate with Twilio?
----------------------------------------------------------------------

🤖 Agent:
Twilio uses Account SID and Auth Token for authentication...

[Conversation continues...]
```

## Common Use Cases

### Use Case 1: Quick Integration
```python
from src.agent.claude_agent import ClaudeAPIAgent

agent = ClaudeAPIAgent()
response = agent.process_request("I want to accept payments")
print(response)
```

### Use Case 2: Custom Configuration
```python
agent = ClaudeAPIAgent(
    model="claude-sonnet-4-5-20250929",
    max_tokens=8192,
    max_iterations=15
)

response = agent.process_request("Complex integration request...")
```

### Use Case 3: Conversation with History
```python
agent = ClaudeAPIAgent()

# First question
response1 = agent.process_request("I need email integration")

# Follow-up (agent remembers context)
response2 = agent.process_request("How do I add attachments?")

# View history
history = agent.get_conversation_history()
```

### Use Case 4: Error Handling
```python
from src.agent.claude_agent import ClaudeAgentError
from src.utils.exceptions import ValidationError

try:
    response = agent.process_request(user_input)
    return {'success': True, 'data': response}
except ValidationError as e:
    return {'success': False, 'error': e.message, 'suggestion': e.suggestion}
except ClaudeAgentError as e:
    return {'success': False, 'error': 'Agent error', 'details': str(e)}
```

### Use Case 5: Batch Processing
```python
agent = ClaudeAPIAgent()

requests = [
    "I want to send SMS",
    "I need payment processing",
    "How do I send emails?"
]

for req in requests:
    response = agent.process_request(req)
    process_response(response)

    # Clear history between different topics
    agent.clear_history()
```

## Tips

**Performance:**
- Reuse agent instance across requests (don't create new agent each time)
- Clear history between unrelated topics to save tokens
- Use appropriate max_tokens based on expected response length

**Error Handling:**
- Always validate inputs before sending to agent
- Catch specific exceptions for better error handling
- Use structured error responses

**Cost Optimization:**
- Shorter queries → faster responses → lower cost
- Clear history when switching topics
- Use claude-haiku model for simple queries (if available)

**Best Practices:**
- Set environment variables via .env file (don't hardcode)
- Log conversations for debugging
- Test with various inputs
- Handle edge cases gracefully

## Troubleshooting

**Issue: API key not found**
```
Solution: export ANTHROPIC_API_KEY=your-key
Or: Add to .env file and load with python-dotenv
```

**Issue: Import errors**
```
Solution: Run from project root
Or: Add project root to sys.path
```

**Issue: Slow responses**
```
Solution: Normal for first request (model loading)
Subsequent requests faster
Use smaller max_tokens if possible
```

**Issue: Validation errors**
```
Solution: Check input requirements (non-empty, length limits)
See error_handling_demo.py for examples
```

## Next Steps

After running examples:
1. Try the interactive CLI: `python agent.py`
2. Read the full documentation in `docs/`
3. Explore the codebase in `src/`
4. Run tests: `python run_tests.py`
5. Build your own integration!

## Resources

- [Main README](../README.md)
- [Getting Started Guide](../docs/GETTING_STARTED.md)
- [API Reference](../docs/API_REFERENCE.md)
- [Usage Guide](../docs/USAGE_GUIDE.md)
- [Troubleshooting](../docs/TROUBLESHOOTING.md)
