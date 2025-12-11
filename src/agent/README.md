# Agent Core

This directory contains the central agent that orchestrates all tools using the ReAct pattern.

## What is an Agent?

An **agent** is an AI system that can autonomously:
1. **Reason** about what to do next
2. **Act** by using tools
3. **Observe** the results
4. **Iterate** until the task is complete

Unlike traditional programs that follow fixed logic, agents can adapt and make decisions based on context.

## The ReAct Pattern

**ReAct** = **Re**asoning + **Act**ing

This pattern, introduced in 2023, allows agents to think step-by-step while using tools:

```
Loop until done:
  1. Thought: "I need to find the right API"
  2. Action: Use pattern_matcher tool
  3. Observation: "Found Twilio with 95% confidence"

  4. Thought: "Now I need documentation"
  5. Action: Use doc_fetcher tool
  6. Observation: "Retrieved Twilio docs"

  7. Thought: "I can generate code now"
  8. Action: Use code_generator tool
  9. Observation: "Generated 250 lines of code"

  10. Thought: "Task complete!"
  11. Action: FINISH
```

## Architecture

```
APIIntegrationAgent
├── Conversation History
│   └── Tracks all interactions for context
│
├── Tool Registry
│   ├── pattern_matcher (finds right API)
│   ├── doc_fetcher (gets current docs)
│   └── code_generator (creates code)
│
├── ReAct Loop
│   ├── _think() - Decides next action
│   ├── _act() - Executes tool
│   ├── _observe() - Processes result
│   └── _update_context() - Updates state
│
└── Response Formatter
    └── Formats output for user
```

## Usage

### Basic Usage

```python
from src.agent.core import APIIntegrationAgent

# Create agent
agent = APIIntegrationAgent()

# Process request
response = agent.process_request("I want to send SMS messages")

# View response
print(response)
```

### With Conversation History

```python
agent = APIIntegrationAgent()

# First request
response1 = agent.process_request("I need payment processing")
print(response1)

# Follow-up (agent remembers context)
response2 = agent.process_request("Tell me more about the authentication")

# View conversation history
history = agent.get_conversation_history()
for entry in history:
    print(f"{entry['role']}: {entry['content'][:100]}...")
```

### Custom Configuration

```python
# Create agent with custom max iterations
agent = APIIntegrationAgent(max_iterations=20)

# Process complex multi-step request
response = agent.process_request(
    "I want to build a system that sends SMS when payments are received"
)

# Clear history when starting fresh conversation
agent.clear_history()
```

## How It Works

### The ReAct Loop (Simplified Version)

This is Step 6's simplified version. Step 8 will add Claude API for full LLM reasoning.

**Current implementation:**
- Rule-based reasoning (`_think()` uses if/else logic)
- Deterministic decision tree
- Demonstrates the ReAct pattern structure

**Step 8 will add:**
- Claude API for actual LLM reasoning
- Natural language thought process
- Adaptive decision making

### Decision Flow

```python
def _think(request, context):
    if no API matched yet:
        return use pattern_matcher

    elif no docs fetched:
        return use doc_fetcher

    elif no code generated:
        return use code_generator

    else:
        return FINISH
```

### Tool Execution

```python
def _act(action, params):
    if action == 'pattern_matcher':
        return match_use_case_to_api(**params)

    elif action == 'doc_fetcher':
        return fetch_api_docs(**params)

    elif action == 'code_generator':
        return generate_integration_code(**params)
```

### Context Updates

After each tool execution, context is updated:

```python
Context after pattern_matcher:
{
    'matched_api': {
        'api_id': 'twilio',
        'api_name': 'Twilio',
        'score': 0.95,
        'confidence': 'high'
    },
    'all_matches': [...]
}

Context after doc_fetcher:
{
    'matched_api': {...},
    'api_docs': {
        'title': 'Twilio SMS API',
        'sections': [...],
        'code_examples': [...]
    }
}

Context after code_generator:
{
    'matched_api': {...},
    'api_docs': {...},
    'generated_code': "import os\nimport logging...",
    'code_filename': 'twilio_send_sms.py'
}
```

## Conversation History

The agent maintains a complete conversation history:

```python
{
    'role': 'user',
    'content': 'I want to send SMS',
    'timestamp': '2025-12-11T10:30:00',
    'metadata': {}
},
{
    'role': 'agent',
    'content': 'Thought: Need to identify which API...',
    'timestamp': '2025-12-11T10:30:01',
    'metadata': {'iteration': 0, 'decision': {...}}
},
{
    'role': 'tool',
    'content': 'Action: pattern_matcher',
    'timestamp': '2025-12-11T10:30:02',
    'metadata': {'params': {...}, 'result': {...}}
}
```

**Benefits:**
- Debugging (trace what happened)
- Analytics (measure performance)
- Context for follow-up questions
- Audit trail

## Response Formatting

The agent formats responses to be helpful and actionable:

```
I recommend using Twilio for SMS messaging.

Why Twilio? Matches keywords: sms, send, message

Here's production-ready Python code:

```python
[... code ...]
```

This code includes:
- Environment variable configuration (secure)
- Comprehensive error handling with retries
- Type hints and docstrings
- Input validation
- Logging for debugging

To use this integration:
1. Set up environment variables (see .env.example)
2. Install dependencies: pip install -r requirements.txt
3. Run the code!

Official documentation: https://twilio.com/docs/api
```

## Design Decisions

### 1. Lazy Tool Loading

Tools are imported only when first used:

**Why?**
- Faster agent startup
- Avoids circular import issues
- Only loads what's needed

**Trade-off:**
- First request is slightly slower
- For our use case (interactive CLI), this is fine

### 2. Conversation History Tracking

Every interaction is logged:

**Why?**
- Enables follow-up questions
- Debugging and analytics
- Transparency (see what agent did)

**Trade-off:**
- Memory usage grows with long conversations
- Solution: Implement history limits or summarization

### 3. Max Iterations Safety

Default limit of 10 iterations:

**Why?**
- Prevents infinite loops
- Bounds computational cost
- Forces agent to finish or fail gracefully

**When to increase:**
- Very complex multi-step tasks
- Deep research questions
- Multiple API integrations

### 4. Simplified Reasoning (Step 6)

Current version uses if/else logic:

**Why start simple?**
- Demonstrates ReAct pattern structure
- Easy to test and debug
- No API costs during development

**Step 8 upgrade:**
- Replace `_think()` with Claude API call
- Natural language reasoning
- Adaptive decision making

## Extending the Agent

### Adding a New Tool

1. Create tool function in appropriate module
2. Add to tool registry in `_load_tools()`:

```python
from src.tools.my_tool import my_function
self.tools['my_tool'] = my_function
```

3. Add handling in `_act()`:

```python
elif action == 'my_tool':
    result = self.tools['my_tool'](**params)
    return result
```

4. Add observation logic in `_observe()`:

```python
elif action == 'my_tool':
    return f"My tool returned: {result['data']}"
```

### Customizing Response Format

Modify `_format_response()` to change output:

```python
def _format_response(self, user_request, context):
    # Add your custom formatting logic
    return custom_formatted_string
```

### Adding Memory/Persistence

Currently, conversation history is in-memory only. To add persistence:

```python
def save_history(self, filepath):
    import json
    with open(filepath, 'w') as f:
        json.dump(self.conversation_history, f)

def load_history(self, filepath):
    import json
    with open(filepath, 'r') as f:
        self.conversation_history = json.load(f)
```

## Testing

See `tests/test_agent_core.py` for unit tests.

To test manually:

```bash
python src/agent/core.py
```

This runs the demo with sample requests.

## Next Steps

**Step 7:** Design comprehensive system prompts for Claude
**Step 8:** Integrate Claude API to replace rule-based reasoning with LLM
**Step 9:** Build interactive CLI with rich formatting

The agent core is the foundation - Steps 7-9 will make it production-ready!
