#!/usr/bin/env python3
"""
Multi-Turn Conversation Example

This example demonstrates how the agent maintains context across multiple
questions, enabling natural follow-up conversations.

What this example shows:
- Initial request
- Follow-up questions that reference earlier context
- Conversation history tracking
- Context preservation across turns

Run:
    export ANTHROPIC_API_KEY=your-api-key-here
    python examples/multi_turn_conversation.py
"""

import os
import sys
from pathlib import Path

project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.agent.claude_agent import ClaudeAPIAgent


def print_separator(char="-", length=70):
    """Print a separator line."""
    print(char * length)


def display_exchange(turn_num, user_message, agent_response):
    """Display a conversation exchange."""
    print(f"\n{'=' * 70}")
    print(f"Turn {turn_num}")
    print('=' * 70)
    print(f"\n👤 You: {user_message}")
    print_separator()
    print(f"\n🤖 Agent:")
    print(agent_response)
    print()


def main():
    """Run multi-turn conversation example."""

    print("=" * 70)
    print("API Integration Agent - Multi-Turn Conversation Example")
    print("=" * 70)
    print()
    print("This example shows how the agent maintains context across")
    print("multiple questions, enabling natural conversations.")
    print()

    # Check for API key
    if not os.getenv('ANTHROPIC_API_KEY'):
        print("❌ Error: ANTHROPIC_API_KEY environment variable not set")
        return

    # Create agent
    print("Creating agent...")
    agent = ClaudeAPIAgent()
    print("✅ Agent created")

    # Conversation scenario: User wants to send SMS, then asks follow-up questions
    conversation = [
        ("I want to send SMS messages to users", 1),
        ("How do I authenticate with Twilio?", 2),
        ("What about error handling?", 3),
        ("Can you show me how to send to multiple recipients?", 4),
    ]

    print("\n" + "=" * 70)
    print("Starting Conversation")
    print("=" * 70)

    for user_message, turn_num in conversation:
        # Send request
        response = agent.process_request(user_message)

        # Display exchange
        display_exchange(turn_num, user_message, response)

    # Show conversation history
    print("\n" + "=" * 70)
    print("Conversation History")
    print("=" * 70)
    print()

    history = agent.get_conversation_history()
    print(f"Total entries in history: {len(history)}")
    print()

    print("Summary of conversation:")
    for idx, entry in enumerate(history, 1):
        role = entry['role'].capitalize()
        content = entry['content']

        # Truncate long content
        if len(content) > 100:
            content = content[:100] + "..."

        print(f"{idx}. {role}: {content}")

    print()
    print("=" * 70)
    print("Example complete!")
    print("=" * 70)
    print()
    print("Key Takeaways:")
    print("✅ Agent remembered we're talking about Twilio/SMS")
    print("✅ Follow-up questions didn't need to repeat context")
    print("✅ Agent provided relevant answers based on previous exchanges")
    print("✅ Conversation history is preserved for the entire session")
    print()
    print("In a real application:")
    print("- Users can ask clarifying questions")
    print("- Agent provides contextual responses")
    print("- No need to repeat information")
    print("- Natural conversation flow")


if __name__ == "__main__":
    main()
