# Claude API Integration Guide

This guide explains how the agent integrates with Claude API for intelligent reasoning.

## Overview

**Step 6** created the agent structure with rule-based reasoning.
**Step 7** designed comprehensive prompts to guide LLM behavior.
**Step 8** (this step) replaces rules with Claude's intelligent reasoning.

### Before (Step 6): Rule-Based

```python
def _think(request, context):
    if not has_api_match:
        return 'pattern_matcher'
    elif not has_docs:
        return 'doc_fetcher'
    # Simple if/else decision tree
```

### After (Step 8): Claude-Powered

```python
def process_request(request):
    response = claude.messages.create(
        model="claude-sonnet-4-5",
        system=SYSTEM_PROMPT,  # From Step 7
        tools=TOOL_DESCRIPTIONS,  # From Step 7
        messages=[{"role": "user", "content": request}]
    )
    # Claude decides what to do!
```

## Architecture

```
User Request
     ↓
ClaudeAPIAgent.process_request()
     ↓
┌────────────────────────────────────┐
│   Claude API (ReAct Loop)          │
│                                    │
│  1. Receive request + tools       │
│  2. Reason about what to do       │
│  3. Decide: use tool or respond   │
│                                    │
│  If tool use:                     │
│    → Return tool_use request      │
│    → Agent executes tool          │
│    → Send result back to Claude   │
│    → Loop back to step 2          │
│                                    │
│  If done:                         │
│    → Return text response         │
│    → Agent returns to user        │
└────────────────────────────────────┘
```

## Key Components

### 1. ClaudeAPIAgent Class

Main class that integrates with Claude:

```python
class ClaudeAPIAgent:
    """
    Agent powered by Claude's reasoning.

    Key methods:
    - process_request(): Main entry point
    - _execute_tool(): Run tools when Claude requests
    - _format_tool_result(): Format results for Claude
    """
```

### 2. Initialization

```python
agent = ClaudeAPIAgent(
    api_key="sk-ant-...",  # Or set ANTHROPIC_API_KEY env var
    model="claude-sonnet-4-5-20250929",
    max_tokens=4096,
    max_iterations=10
)
```

**Parameters:**
- `api_key`: Anthropic API key (required)
- `model`: Which Claude model to use
- `max_tokens`: Maximum response length
- `max_iterations`: Safety limit on ReAct loop

### 3. The ReAct Loop

The complete flow:

```
Iteration 1:
  → Send to Claude: user request + system prompt + tools
  ← Claude returns: tool_use (pattern_matcher)
  → Execute: pattern_matcher("send SMS")
  → Send to Claude: tool result

Iteration 2:
  ← Claude returns: tool_use (doc_fetcher)
  → Execute: doc_fetcher("twilio")
  → Send to Claude: tool result

Iteration 3:
  ← Claude returns: tool_use (code_generator)
  → Execute: code_generator("twilio", "send_sms")
  → Send to Claude: tool result

Iteration 4:
  ← Claude returns: text response (final answer)
  → Return to user
```

## Claude API Integration Details

### Message Format

Claude expects messages in this format:

```python
messages = [
    {
        "role": "user",
        "content": "I want to send SMS"
    },
    {
        "role": "assistant",
        "content": [
            {
                "type": "text",
                "text": "Let me help you..."
            },
            {
                "type": "tool_use",
                "id": "toolu_123",
                "name": "pattern_matcher",
                "input": {"user_query": "send SMS"}
            }
        ]
    },
    {
        "role": "user",
        "content": [
            {
                "type": "tool_result",
                "tool_use_id": "toolu_123",
                "content": "{\"success\": true, \"matches\": [...]}"
            }
        ]
    }
]
```

### Tool Use Flow

**Step 1: Claude requests tool**

```python
response = client.messages.create(
    model="claude-sonnet-4-5",
    system=SYSTEM_PROMPT,
    tools=TOOL_DESCRIPTIONS,
    messages=[{"role": "user", "content": "Send SMS"}]
)

# response.stop_reason == "tool_use"
# response.content == [
#     {"type": "text", "text": "Let me find the right API..."},
#     {"type": "tool_use", "id": "...", "name": "pattern_matcher", "input": {...}}
# ]
```

**Step 2: Execute tool**

```python
tool_use = response.content[1]  # The tool_use block

result = execute_tool(
    tool_use.name,      # "pattern_matcher"
    tool_use.input      # {"user_query": "send SMS"}
)
# result = {"success": true, "matches": [...]}
```

**Step 3: Send result back**

```python
messages.append({
    "role": "assistant",
    "content": response.content  # Claude's previous response
})

messages.append({
    "role": "user",
    "content": [
        {
            "type": "tool_result",
            "tool_use_id": tool_use.id,
            "content": json.dumps(result)
        }
    ]
})

# Continue conversation - Claude will process the result
response2 = client.messages.create(
    model="claude-sonnet-4-5",
    system=SYSTEM_PROMPT,
    tools=TOOL_DESCRIPTIONS,
    messages=messages
)
```

### Stop Reasons

Claude's `stop_reason` tells us what to do next:

| Stop Reason | Meaning | Action |
|-------------|---------|--------|
| `tool_use` | Claude wants to use tools | Execute tools, send results, continue |
| `end_turn` | Claude finished responding | Extract text, return to user |
| `max_tokens` | Hit token limit | Extract text (may be truncated) |
| `stop_sequence` | Hit stop sequence | Rare - extract text |

## Code Walkthrough

### process_request() Method

```python
def process_request(self, user_request: str) -> str:
    # 1. Initialize conversation
    messages = [{"role": "user", "content": user_request}]

    # 2. ReAct loop
    for iteration in range(max_iterations):
        # 3. Call Claude
        response = client.messages.create(
            model=self.model,
            system=self.system_prompt,  # From Step 7!
            tools=self.tool_descriptions,  # From Step 7!
            messages=messages
        )

        # 4. Add Claude's response to conversation
        messages.append({
            "role": "assistant",
            "content": response.content
        })

        # 5. Check what Claude wants to do
        if response.stop_reason == "end_turn":
            # Done! Return text response
            return extract_text(response)

        elif response.stop_reason == "tool_use":
            # Claude wants tools

            # 6. Extract tool uses from response
            tool_uses = [
                block for block in response.content
                if block.type == "tool_use"
            ]

            # 7. Execute each tool
            tool_results = []
            for tool_use in tool_uses:
                result = self._execute_tool(
                    tool_use.name,
                    tool_use.input
                )

                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": tool_use.id,
                    "content": json.dumps(result)
                })

            # 8. Send results back to Claude
            messages.append({
                "role": "user",
                "content": tool_results
            })

            # Loop continues - Claude processes results
```

### _execute_tool() Method

```python
def _execute_tool(self, tool_name: str, tool_input: dict) -> dict:
    """
    Execute the requested tool and return result.
    """
    if tool_name == 'pattern_matcher':
        # Call our pattern_matcher tool
        return match_use_case_to_api(**tool_input)

    elif tool_name == 'doc_fetcher':
        # Call our doc_fetcher tool
        return fetch_api_docs(**tool_input)

    elif tool_name == 'code_generator':
        # Call our code_generator tool
        generator = PythonCodeGenerator()
        return generator.generate_integration_code(**tool_input)

    else:
        return {"success": False, "error": f"Unknown tool: {tool_name}"}
```

## Error Handling

### API Errors

```python
try:
    response = client.messages.create(...)
except anthropic.APIError as e:
    logger.error(f"API error: {e}")
    return "I encountered an API error. Please try again."
```

### Tool Execution Errors

```python
try:
    result = execute_tool(name, input)
except Exception as e:
    # Return error in structured format
    result = {
        "success": False,
        "error": str(e)
    }
    # Claude will see the error and handle appropriately
```

### Max Iterations

```python
for iteration in range(max_iterations):
    # ... ReAct loop ...

# After max iterations
return "Reached maximum reasoning steps. Please rephrase request."
```

## Environment Setup

### Required Environment Variable

```bash
# Set your Anthropic API key
export ANTHROPIC_API_KEY=sk-ant-xxxxxxxxxxxxx
```

Or in `.env` file:
```
ANTHROPIC_API_KEY=sk-ant-xxxxxxxxxxxxx
```

### Getting an API Key

1. Go to https://console.anthropic.com/
2. Sign up / log in
3. Navigate to API Keys
4. Create new key
5. Copy and set as environment variable

## Usage Examples

### Basic Usage

```python
from src.agent.claude_agent import ClaudeAPIAgent

# Create agent (loads ANTHROPIC_API_KEY from environment)
agent = ClaudeAPIAgent()

# Process request
response = agent.process_request("I want to send SMS messages")
print(response)
```

### With Custom Configuration

```python
agent = ClaudeAPIAgent(
    api_key="sk-ant-...",  # Explicit API key
    model="claude-opus-4-5-20251101",  # Use Opus for complex tasks
    max_tokens=8192,  # Longer responses
    max_iterations=15  # More reasoning steps
)

response = agent.process_request("Build a payment system with webhooks")
```

### Conversation History

```python
agent = ClaudeAPIAgent()

# First request
response1 = agent.process_request("I need payment processing")

# Follow-up (agent has context)
response2 = agent.process_request("Tell me more about Stripe webhooks")

# View history
history = agent.get_conversation_history()
for entry in history:
    print(f"{entry['role']}: {entry['content'][:100]}...")
```

## Debugging

### Enable Verbose Logging

```python
import logging

# Set to DEBUG for detailed output
logging.basicConfig(level=logging.DEBUG)

agent = ClaudeAPIAgent()
response = agent.process_request("...")

# You'll see:
# - Each Claude API call
# - Tool executions
# - Results returned
# - Stop reasons
```

### Inspect Messages

```python
agent = ClaudeAPIAgent()
response = agent.process_request("...")

# Check what messages were sent to Claude
print("Messages sent to Claude:")
for msg in agent.current_messages:
    print(f"{msg['role']}: {msg['content']}")
```

## Performance Considerations

### Token Usage

- System prompt: ~1,500 tokens
- Tool descriptions: ~800 tokens
- Each message: ~100-500 tokens
- Typical conversation: 5,000-10,000 tokens

**Cost estimate** (Claude Sonnet 4.5):
- Input: $3 per million tokens
- Output: $15 per million tokens
- Typical request: $0.05-0.15

### Latency

- First API call: ~2-3 seconds
- Each tool use: +1-2 seconds
- Typical request: 6-10 seconds total

**Optimization strategies:**
- Use haiku for simple requests
- Cache system prompt (Claude supports prompt caching)
- Parallel tool execution (future enhancement)

## Comparison: Step 6 vs Step 8

| Aspect | Step 6 (Rule-Based) | Step 8 (Claude-Powered) |
|--------|---------------------|-------------------------|
| **Reasoning** | If/else logic | Natural language |
| **Flexibility** | Fixed decision tree | Adaptive |
| **Edge cases** | Need to pre-code | Claude handles |
| **Transparency** | Clear logic flow | Claude's thought process |
| **Cost** | Free | ~$0.10 per request |
| **Latency** | Instant | ~10 seconds |
| **Quality** | Basic | High-quality |

**When to use each:**

**Step 6 (Rule-Based):**
- Testing without API costs
- Very simple, predictable requests
- Offline/local operation

**Step 8 (Claude-Powered):**
- Production use
- Complex, nuanced requests
- Need high-quality responses
- Handle unexpected situations

## Next Steps

**Step 9**: Build interactive CLI with rich formatting
**Step 10**: Add comprehensive testing
**Step 11**: Improve error handling
**Step 12**: Documentation and examples

## Troubleshooting

### "APIError: Invalid API key"

**Solution**: Check ANTHROPIC_API_KEY is set correctly
```bash
echo $ANTHROPIC_API_KEY  # Should show sk-ant-...
```

### "Tool execution failed"

**Solution**: Check that tools are working independently
```python
from src.tools.pattern_matcher import match_use_case_to_api

result = match_use_case_to_api("send SMS")
print(result)  # Should return matches
```

### "Reached maximum iterations"

**Solution**: Increase max_iterations or simplify request
```python
agent = ClaudeAPIAgent(max_iterations=20)
```

### "Module not found: anthropic"

**Solution**: Install Anthropic SDK
```bash
pip install anthropic
```

## Resources

- [Claude API Documentation](https://docs.anthropic.com/)
- [Tool Use Guide](https://docs.anthropic.com/claude/docs/tool-use)
- [Best Practices](https://docs.anthropic.com/claude/docs/best-practices)
- [Rate Limits](https://docs.anthropic.com/claude/reference/rate-limits)
