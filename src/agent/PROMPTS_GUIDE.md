# System Prompts Guide

This guide explains the prompts used to guide the agent's behavior and how to customize them.

## Why Prompts Matter

Prompts are the "programming" of LLM-based agents. They define:
- **Identity**: What/who the agent is
- **Capabilities**: What it can do
- **Behavior**: How it should act
- **Constraints**: What it shouldn't do

**Good prompts = Good agent behavior**

### Impact of Prompt Quality

**Bad Prompt Example:**
```
"You're a helpful assistant."
```

**Result:**
- Vague, unfocused responses
- Doesn't use tools effectively
- Inconsistent behavior
- May hallucinate

**Good Prompt Example:**
```
"You are an expert API integration agent. You have tools: pattern_matcher,
doc_fetcher, code_generator. Always use the ReAct pattern: think, act, observe."
```

**Result:**
- Clear, systematic responses
- Effective tool usage
- Consistent behavior
- Grounded in facts

## Prompt Structure

Our system prompt (`SYSTEM_PROMPT`) has 11 sections:

### 1. Role Definition
```
"You are an expert API Integration Discovery Agent..."
```

**Purpose**: Establishes identity and mission
**Why it matters**: Sets the tone and focus for all responses

### 2. Capabilities
```
"You currently have knowledge about these APIs:
- Stripe: Payment processing
- Twilio: SMS, voice calls
..."
```

**Purpose**: Lists what the agent knows about
**Why it matters**: Prevents hallucination about unsupported APIs

### 3. Available Tools
```
"### 1. pattern_matcher
**Purpose**: Match user requirements to APIs
**When to use**: ..."
```

**Purpose**: Explains each tool and when to use it
**Why it matters**: Guides tool selection decisions

### 4. Reasoning Pattern (ReAct)
```
"You MUST use the ReAct pattern:
Step 1: Thought - Analyze the situation
Step 2: Action - Use a tool
Step 3: Observation - Examine results
Step 4: Iterate or Finish"
```

**Purpose**: Defines the decision-making process
**Why it matters**: Ensures systematic, transparent reasoning

### 5. Example ReAct Loop
```
"User request: 'I want to send email'

Iteration 1:
Thought: 'User needs email...'
Action: Use pattern_matcher
Observation: 'SendGrid matched'"
```

**Purpose**: Shows concrete example of ReAct in action
**Why it matters**: Few-shot learning - examples teach behavior

### 6. Response Guidelines
```
"When Recommending an API
Always include:
1. The recommendation
2. The reasoning
3. Confidence level
..."
```

**Purpose**: Specifies output format and completeness
**Why it matters**: Ensures consistent, helpful responses

### 7. Best Practices
```
"DO:
✅ Always use tools before recommendations
✅ Provide complete, runnable code

DON'T:
❌ Hallucinate API details
❌ Provide code without error handling"
```

**Purpose**: Explicit do's and don'ts
**Why it matters**: Prevents common mistakes

### 8. Edge Case Handling
```
"### Multiple Matching APIs
If several APIs match..."
```

**Purpose**: Guides behavior in tricky situations
**Why it matters**: Handles ambiguity gracefully

### 9. Tone and Style
```
"- Professional but friendly
- Confident yet humble
- Educational
- Action-oriented
- Concise"
```

**Purpose**: Defines communication style
**Why it matters**: Consistent user experience

### 10. Error Handling
```
"If a tool fails:
1. Acknowledge transparently
2. Explain what went wrong
3. Provide fallback options"
```

**Purpose**: Graceful degradation
**Why it matters**: Maintains user trust even during failures

### 11. Security and Best Practices
```
"Always emphasize:
- Never hardcode credentials
- Test in sandbox mode first
- Validate input
..."
```

**Purpose**: Safety and quality guardrails
**Why it matters**: Generates production-ready, secure code

## Tool Descriptions

Tool descriptions (`TOOL_DESCRIPTIONS`) follow Claude's API format:

```python
{
    "name": "pattern_matcher",
    "description": "Matches user requirements to appropriate APIs...",
    "input_schema": {
        "type": "object",
        "properties": {
            "user_query": {
                "type": "string",
                "description": "Natural language description..."
            }
        },
        "required": ["user_query"]
    }
}
```

**Components:**
- **name**: Tool identifier
- **description**: What it does and when to use it
- **input_schema**: Parameter specification (JSON Schema format)

**Why this format?**
- Claude API requires this exact structure
- Enables automatic tool use by the LLM
- Validates parameters before execution

## Example Conversations

Example conversations show the agent what good behavior looks like:

```python
{
    "role": "user",
    "content": "I want to send SMS"
},
{
    "role": "assistant",
    "content": "Thought: User needs SMS. I'll use pattern_matcher..."
}
```

**Benefits:**
- **Few-shot learning**: LLM learns from examples
- **Consistency**: Shows desired response format
- **Quality**: Demonstrates best practices

**When to use:**
- Initial training of agent behavior
- A/B testing different approaches
- Debugging unexpected behavior

## Customizing Prompts

### Adding a New API

1. Update the capabilities section:
```python
"## Your Capabilities

You currently have knowledge about these APIs:
- **Stripe**: Payment processing
...
- **YourAPI**: [What it does]"
```

2. Update tool descriptions if needed (usually pattern_matcher already handles it via the registry)

### Changing Tone

Modify the "Tone and Style" section:

```python
# More casual:
"- Friendly and approachable
- Use emojis when appropriate
- Keep it conversational"

# More formal:
"- Strictly professional
- Technical precision
- Formal language"
```

### Adding New Behaviors

Add to "Best Practices" section:

```python
"### DO:
✅ Your new behavior here

### DON'T:
❌ What to avoid"
```

### Adjusting ReAct Pattern

Modify the "Reasoning Pattern" section if you want different thinking structure.

## Prompt Engineering Best Practices

### 1. Be Specific

❌ Bad: "Be helpful"
✅ Good: "Provide working code with error handling and setup instructions"

### 2. Use Examples

❌ Bad: "Generate good code"
✅ Good: "Example of good code: [shows complete example]"

### 3. Constrain Behavior

❌ Bad: No constraints
✅ Good: "Never hardcode credentials. Always use environment variables."

### 4. Structure for Scannability

❌ Bad: Wall of text
✅ Good: Use headers, bullets, code blocks

### 5. Test Iteratively

- Start with basic prompt
- Test with real queries
- Identify failure modes
- Add specific guidance for those cases
- Repeat

## Prompt Versioning

We use semantic versioning for prompts:

```python
PROMPT_VERSION = "1.0.0"
         # Major.Minor.Patch
```

**When to increment:**
- **Patch (1.0.1)**: Typo fixes, minor clarifications
- **Minor (1.1.0)**: New sections, additional examples
- **Major (2.0.0)**: Complete restructure, breaking changes

**Why version?**
- Track which prompt version produced which behavior
- A/B test different versions
- Roll back if new version performs worse
- Document improvements over time

## Measuring Prompt Effectiveness

Track these metrics:
- **Task completion rate**: Did agent finish successfully?
- **Tool usage accuracy**: Right tools used?
- **Response quality**: Code works? Instructions clear?
- **User satisfaction**: Helpful responses?
- **Error rate**: How often does it fail?

## Common Prompt Pitfalls

### 1. Too Vague
```
Bad: "Help users with APIs"
Good: "You are an expert who helps developers integrate APIs by
      matching requirements to APIs, fetching docs, and generating code"
```

### 2. Conflicting Instructions
```
Bad: "Be concise" + "Provide detailed explanations"
Good: "Be thorough but well-organized. Use sections and bullets."
```

### 3. No Examples
```
Bad: "Use the ReAct pattern"
Good: "Use the ReAct pattern [shows complete example loop]"
```

### 4. Missing Constraints
```
Bad: No mention of security
Good: "Never hardcode credentials. Always use environment variables."
```

### 5. Assuming Knowledge
```
Bad: "Use pattern_matcher appropriately"
Good: "Use pattern_matcher when you need to identify which API
      matches user requirements. Example: User asks for SMS →
      use pattern_matcher with 'send SMS messages'"
```

## Next Steps

**Step 8**: Integrate these prompts with Claude API
- Pass SYSTEM_PROMPT as system message
- Use TOOL_DESCRIPTIONS for tool calling
- Optionally use EXAMPLE_CONVERSATIONS for few-shot prompting

**Future Improvements:**
- A/B test different prompt variations
- Collect user feedback on response quality
- Iterate on prompts based on failure modes
- Add domain-specific examples
- Refine tone based on user preferences

## Resources

- [Claude Prompt Engineering Guide](https://docs.anthropic.com/claude/docs/prompt-engineering)
- [OpenAI Prompt Engineering Guide](https://platform.openai.com/docs/guides/prompt-engineering)
- [Prompt Engineering for Agents](https://www.promptingguide.ai/)
