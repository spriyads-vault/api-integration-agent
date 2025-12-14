#!/usr/bin/env python3
"""
Advanced Usage Example

This example demonstrates advanced features and custom configuration options.

What this example shows:
- Custom agent configuration (model, max_tokens, max_iterations)
- Conversation history management
- Different types of requests (SMS, payments, email)
- Clearing conversation history
- Accessing agent internals

Run:
    export ANTHROPIC_API_KEY=your-api-key-here
    python examples/advanced_usage.py
"""

import os
import sys
from pathlib import Path

project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.agent.claude_agent import ClaudeAPIAgent


def main():
    """Run advanced usage example."""

    print("=" * 70)
    print("API Integration Agent - Advanced Usage Example")
    print("=" * 70)
    print()

    if not os.getenv('ANTHROPIC_API_KEY'):
        print("❌ Error: ANTHROPIC_API_KEY environment variable not set")
        return

    # ========================================================================
    # Example 1: Custom Configuration
    # ========================================================================

    print("Example 1: Custom Agent Configuration")
    print("-" * 70)
    print()

    agent = ClaudeAPIAgent(
        model="claude-sonnet-4-5-20250929",  # Specify model
        max_tokens=8192,                      # Longer responses
        max_iterations=15                     # More reasoning steps
    )

    print(f"✅ Agent created with custom configuration:")
    print(f"   - Model: {agent.model}")
    print(f"   - Max tokens: {agent.max_tokens}")
    print(f"   - Max iterations: {agent.max_iterations}")
    print()

    # ========================================================================
    # Example 2: Multiple Different Requests
    # ========================================================================

    print("\nExample 2: Handling Different API Requests")
    print("-" * 70)
    print()

    requests = [
        "I want to send SMS messages",
        "How do I accept credit card payments?",
        "I need to send emails to customers",
    ]

    for idx, request in enumerate(requests, 1):
        print(f"\n{idx}. Request: {request}")
        response = agent.process_request(request)

        # Show brief response (first 200 chars)
        brief_response = response[:200] + "..." if len(response) > 200 else response
        print(f"   Response: {brief_response}")

        # Clear history between different topics
        if idx < len(requests):
            agent.clear_history()
            print("   [History cleared for next request]")

    # ========================================================================
    # Example 3: Conversation History Management
    # ========================================================================

    print("\n\nExample 3: Conversation History Management")
    print("-" * 70)
    print()

    # Start fresh
    agent.clear_history()

    # Build up some history
    agent.process_request("I want to integrate Slack")
    agent.process_request("How do I post messages?")
    agent.process_request("Show me error handling")

    # Access history
    history = agent.get_conversation_history()

    print(f"Conversation has {len(history)} entries")
    print()
    print("History breakdown:")

    user_messages = [h for h in history if h['role'] == 'user']
    assistant_messages = [h for h in history if h['role'] == 'assistant']

    print(f"  - User messages: {len(user_messages)}")
    print(f"  - Assistant messages: {len(assistant_messages)}")
    print()

    print("User messages:")
    for idx, msg in enumerate(user_messages, 1):
        print(f"  {idx}. {msg['content']}")

    # ========================================================================
    # Example 4: Accessing Agent Internals
    # ========================================================================

    print("\n\nExample 4: Accessing Agent Internals")
    print("-" * 70)
    print()

    print("Agent properties:")
    print(f"  - Prompt version: {agent.prompt_version}")
    print(f"  - System prompt length: {len(agent.system_prompt)} characters")
    print(f"  - Available tools: {len(agent.tool_descriptions)}")
    print()

    print("Tool descriptions:")
    for tool in agent.tool_descriptions:
        print(f"  - {tool['name']}: {tool['description'][:60]}...")

    # ========================================================================
    # Example 5: Working with Tool Results
    # ========================================================================

    print("\n\nExample 5: Programmatic Access to Tools")
    print("-" * 70)
    print()

    # Load tools
    agent._load_tools()

    print("Available tools:")
    for tool_name in agent.tools.keys():
        print(f"  - {tool_name}")

    # You can also call tools directly (though usually you let the agent do this)
    print()
    print("Example: Calling pattern_matcher directly")

    pattern_matcher = agent.tools['pattern_matcher']
    result = pattern_matcher("send email")

    print(f"  Query: 'send email'")
    print(f"  Success: {result['success']}")
    if result['success'] and result['matches']:
        top_match = result['matches'][0]
        print(f"  Top match: {top_match['api_name']} ({top_match['score']:.2f})")

    # ========================================================================
    # Summary
    # ========================================================================

    print("\n" + "=" * 70)
    print("Advanced Features Summary")
    print("=" * 70)
    print()
    print("✅ Custom configuration (model, tokens, iterations)")
    print("✅ Multiple request types in single session")
    print("✅ Conversation history management (get, clear)")
    print("✅ Access to agent internals (prompts, tools)")
    print("✅ Direct tool access for programmatic use")
    print()
    print("Use Cases:")
    print("- Batch processing multiple different requests")
    print("- Building custom UIs with history display")
    print("- Testing different models/configurations")
    print("- Integrating tools into other applications")
    print("- Analytics on conversation patterns")


if __name__ == "__main__":
    main()
