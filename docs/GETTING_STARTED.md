# Getting Started with API Integration Agent

Welcome! This guide will get you up and running with the API Integration Agent in 5 minutes.

## What is This?

The API Integration Agent is an AI-powered assistant that helps you integrate third-party APIs by:
- Understanding what you want to do
- Finding the right API
- Generating production-ready code
- Providing setup instructions

**Example:**
```
You: "I want to send SMS messages"
Agent: *Generates complete Twilio integration with authentication, error handling, and documentation*
```

## Prerequisites

- **Python 3.10+**
- **Anthropic API Key** ([get one here](https://console.anthropic.com/))
- **Internet connection** (for API calls and documentation fetching)

## Installation

### Step 1: Clone the Repository

```bash
git clone <repository-url>
cd api_agent
```

### Step 2: Create Virtual Environment

```bash
# Create virtual environment
python3 -m venv venv

# Activate it
# On macOS/Linux:
source venv/bin/activate

# On Windows:
venv\Scripts\activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

This installs:
- `anthropic` - Claude API client
- `requests` - HTTP requests
- `beautifulsoup4` - Documentation parsing
- `jinja2` - Code generation
- `rich` - Terminal formatting
- `python-dotenv` - Environment variable management
- `pytest` - Testing framework

### Step 4: Set Up API Key

**Option A: Environment Variable**
```bash
export ANTHROPIC_API_KEY=sk-ant-xxxxxxxxxxxxx
```

**Option B: .env File** (Recommended)
```bash
# Copy example file
cp .env.example .env

# Edit .env and add your key
nano .env  # or use your favorite editor
```

In `.env`:
```
ANTHROPIC_API_KEY=sk-ant-xxxxxxxxxxxxx
```

## Quick Start

### Option 1: Interactive CLI (Recommended)

```bash
python agent.py
```

You'll see:
```
╭──────────────────────────────────────────────────────────╮
│                                                          │
│  🤖 API Integration Discovery Agent                     │
│                                                          │
│  Powered by Claude • v1.0.0                             │
│                                                          │
╰──────────────────────────────────────────────────────────╯

Available commands:
  • Type your request in natural language
  • /help    - Show help
  • /history - View conversation history
  • /clear   - Clear conversation
  • /exit    - Exit the agent

You>
```

Try these requests:
```
I want to send SMS messages
How do I accept credit card payments?
I need to send emails to customers
Show me how to post to Slack
```

### Option 2: Python Script

Create `test.py`:
```python
from src.agent.claude_agent import ClaudeAPIAgent

# Create agent
agent = ClaudeAPIAgent()

# Make request
response = agent.process_request("I want to send SMS messages")

# Display response
print(response)
```

Run it:
```bash
python test.py
```

### Option 3: Run Examples

```bash
# Basic usage
python examples/basic_usage.py

# Multi-turn conversation
python examples/multi_turn_conversation.py

# Advanced features
python examples/advanced_usage.py
```

## First Request

Let's send your first request and understand the output.

### Request

```
You> I want to send SMS messages to users
```

### Response

The agent will:

1. **Understand Your Intent**
   ```
   Analyzing: "send SMS messages"
   ```

2. **Match to API**
   ```
   ✅ Matched: Twilio (95% confidence)
   Reason: Keywords "sms", "send", "message"
   ```

3. **Fetch Documentation**
   ```
   📚 Fetching: Twilio SMS API documentation
   ```

4. **Generate Code**
   ```python
   import os
   import logging
   from typing import Dict, Any
   from twilio.rest import Client

   # Configuration
   class TwilioConfig:
       def __init__(self):
           self.account_sid = os.getenv("TWILIO_ACCOUNT_SID")
           self.auth_token = os.getenv("TWILIO_AUTH_TOKEN")
           self.phone_number = os.getenv("TWILIO_PHONE_NUMBER")

   # Main function
   def send_sms(to: str, message: str) -> Dict[str, Any]:
       """Send SMS message using Twilio."""
       try:
           config = TwilioConfig()

           client = Client(config.account_sid, config.auth_token)

           result = client.messages.create(
               to=to,
               from_=config.phone_number,
               body=message
           )

           return {
               "success": True,
               "message_sid": result.sid,
               "status": result.status
           }

       except Exception as e:
           logging.error(f"Failed to send SMS: {e}")
           return {
               "success": False,
               "error": str(e)
           }

   # Example usage
   if __name__ == "__main__":
       result = send_sms(
           to="+14155551234",
           message="Hello from Twilio!"
       )
       print(result)
   ```

5. **Provide Setup Instructions**
   ```
   To use this code:

   1. Sign up for Twilio: https://www.twilio.com/try-twilio
   2. Get your credentials from the console
   3. Set environment variables:
      export TWILIO_ACCOUNT_SID=your_account_sid
      export TWILIO_AUTH_TOKEN=your_auth_token
      export TWILIO_PHONE_NUMBER=your_twilio_number

   4. Install dependencies:
      pip install twilio

   5. Run the code!
   ```

## What Just Happened?

The agent used three tools in sequence:

1. **Pattern Matcher** - Matched "send SMS" to Twilio API
2. **Doc Fetcher** - Retrieved current Twilio documentation
3. **Code Generator** - Created production-ready Python code

This is the **ReAct pattern** (Reasoning + Acting):
```
Think: "User wants SMS" → Act: Use pattern_matcher → Observe: Found Twilio
Think: "Need docs" → Act: Use doc_fetcher → Observe: Got documentation
Think: "Generate code" → Act: Use code_generator → Observe: Code created
Think: "Done!" → Finish
```

## Supported APIs

Currently supports 5 popular APIs:

| API | Use Cases | Authentication |
|-----|-----------|----------------|
| **Twilio** | SMS, voice calls, WhatsApp | Account SID + Token |
| **Stripe** | Payments, subscriptions, billing | API Key |
| **SendGrid** | Email, transactional emails | API Key |
| **Slack** | Messages, notifications, webhooks | OAuth or Bot Token |
| **GitHub** | Issues, PRs, repositories | Personal Access Token |

## Common Requests

**SMS:**
```
I want to send SMS messages
How do I send text messages to users?
I need Twilio integration
```

**Payments:**
```
I need to accept credit card payments
How do I process payments with Stripe?
I want to create subscriptions
```

**Email:**
```
Send emails to customers
I need transactional email
How do I use SendGrid?
```

**Slack:**
```
Post messages to Slack
Send Slack notifications
Integrate with Slack channels
```

**GitHub:**
```
Create GitHub issues programmatically
I want to interact with GitHub API
Automate GitHub workflows
```

## CLI Commands

While in the interactive CLI:

| Command | Description |
|---------|-------------|
| `/help` | Show help and usage guide |
| `/history` | View conversation history |
| `/clear` | Clear conversation and start fresh |
| `/exit` or `/quit` | Exit the CLI |
| `Ctrl+C` | Interrupt (asks if you want to exit) |

## Next Steps

**Try These:**

1. **Ask Follow-up Questions**
   ```
   You> I want to send SMS
   Agent> [Provides Twilio integration]

   You> How do I handle errors?
   Agent> [Explains error handling for Twilio]

   You> Show me retry logic
   Agent> [Adds retry mechanism to code]
   ```

2. **Request Different APIs**
   ```
   You> Now I need payment processing
   Agent> [Switches to Stripe integration]
   ```

3. **Get Specific Features**
   ```
   You> I want to send SMS with attachments
   You> Add rate limiting to the code
   You> Show me how to send bulk messages
   ```

4. **Explore Examples**
   ```bash
   ls examples/
   python examples/advanced_usage.py
   ```

5. **Run Tests**
   ```bash
   python run_tests.py
   ```

## Tips for Best Results

**Be Specific:**
```
❌ "Help me with API"
✅ "I want to send SMS messages to users when they sign up"
```

**Provide Context:**
```
❌ "How do I authenticate?"
✅ "How do I authenticate with Twilio for SMS?"
```

**Ask Follow-ups:**
```
Start: "I want to accept payments"
Follow-up: "How do I handle webhooks?"
Follow-up: "Show me refund logic"
```

**Request What You Need:**
```
"Add error handling"
"Include retry logic"
"Show me test cases"
"Add logging"
```

## Troubleshooting

### Issue: API Key Not Found

**Error:**
```
ValueError: Anthropic API key required.
```

**Solution:**
```bash
export ANTHROPIC_API_KEY=sk-ant-xxxxxxxxxxxxx
```

Or add to `.env` file.

### Issue: Import Errors

**Error:**
```
ModuleNotFoundError: No module named 'anthropic'
```

**Solution:**
```bash
pip install -r requirements.txt
```

### Issue: Rich Not Available

**Warning:**
```
⚠️  Rich library not available. Using plain text mode.
```

**Solution:**
```bash
pip install rich
```

Or continue in plain text mode (fully functional).

### Issue: Slow Responses

**Normal:**
- First request: 5-15 seconds (model loading)
- Subsequent requests: 3-8 seconds

**If slower:**
- Check internet connection
- Claude API may be under load
- Try again in a moment

## Get Help

**Documentation:**
- [Usage Guide](USAGE_GUIDE.md) - Comprehensive usage
- [API Reference](API_REFERENCE.md) - Complete API docs
- [Troubleshooting](TROUBLESHOOTING.md) - Common issues
- [Examples](../examples/README.md) - Code examples

**Code:**
- [Main README](../README.md) - Project overview
- [Tests](../tests/README.md) - Testing guide
- [Examples](../examples/) - Example scripts

**Need More Help?**
- Check [Troubleshooting Guide](TROUBLESHOOTING.md)
- Review [examples/](../examples/)
- Read error messages carefully (they include suggestions!)

## What's Next?

Now that you're set up:

1. **Explore the CLI** - Try different API requests
2. **Run Examples** - See advanced usage patterns
3. **Read the Guides** - Dive deeper into features
4. **Build Something** - Integrate an API into your project!

**Happy integrating!** 🚀
