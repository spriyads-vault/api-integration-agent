#!/usr/bin/env python3
"""
Basic Usage Example

This example demonstrates the simplest way to use the API Integration Agent.

What this example shows:
- Setting up the agent with an API key
- Sending a basic request
- Receiving and displaying the response

Run:
    export ANTHROPIC_API_KEY=your-api-key-here
    python examples/basic_usage.py
"""

import os
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.agent.claude_agent import ClaudeAPIAgent


def main():
    """Run basic usage example."""

    print("=" * 70)
    print("API Integration Agent - Basic Usage Example")
    print("=" * 70)
    print()

    # Check for API key
    if not os.getenv('ANTHROPIC_API_KEY'):
        print("❌ Error: ANTHROPIC_API_KEY environment variable not set")
        print()
        print("To run this example:")
        print("1. Get an API key from https://console.anthropic.com/")
        print("2. Set environment variable: export ANTHROPIC_API_KEY=your-key")
        print("3. Run again: python examples/basic_usage.py")
        return

    # Create agent
    print("Creating agent...")
    agent = ClaudeAPIAgent()
    print("✅ Agent created successfully")
    print()

    # Make a simple request
    print("Sending request: 'I want to send SMS messages to users'")
    print("-" * 70)
    print()

    response = agent.process_request("I want to send SMS messages to users")

    # Display response
    print("Agent Response:")
    print("-" * 70)
    print(response)
    print()

    print("=" * 70)
    print("Example complete!")
    print("=" * 70)
    print()
    print("What happened:")
    print("1. Agent understood you want to send SMS")
    print("2. Agent matched your request to Twilio API")
    print("3. Agent generated production-ready Python code")
    print("4. Agent provided setup instructions")
    print()
    print("Next steps:")
    print("- Try asking follow-up questions")
    print("- Request different APIs (payments, email, Slack, GitHub)")
    print("- Use the interactive CLI: python agent.py")


if __name__ == "__main__":
    main()
