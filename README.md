# API Integration Discovery Agent 🤖

An intelligent agent powered by Claude that helps developers integrate third-party APIs by fetching documentation, understanding requirements, and generating production-ready code.

## 🎯 What Does This Do?

Instead of manually reading API documentation and figuring out authentication, error handling, and best practices, this agent:

1. **Understands your intent**: "I want to send SMS" → Suggests Twilio
2. **Fetches relevant docs**: Retrieves official documentation for the API
3. **Generates working code**: Creates production-ready Python with proper error handling
4. **Iterates with you**: Answers follow-up questions and refines code

## ✨ Features

- 🔍 **Smart API Discovery**: Matches your use case to the right API
- 📚 **Live Documentation Fetching**: Pulls latest info from official sources
- 🐍 **Production-Ready Code**: Generates Python code with:
  - Proper authentication
  - Comprehensive error handling
  - Environment variable management
  - Type hints and docstrings
  - Usage examples
- 🧠 **ReAct Agent Pattern**: Transparent reasoning process (think → act → observe)
- 💬 **Interactive CLI**: Beautiful terminal interface with syntax highlighting

## 🏗️ Architecture

```
api_agent/
├── src/
│   ├── agent/          # Core agent logic and ReAct loop
│   ├── cli/            # Interactive command-line interface
│   ├── tools/          # Agent tools (doc fetcher, pattern matcher)
│   └── generators/     # Code generation modules
├── knowledge/          # API registry and integration patterns (JSON)
├── templates/          # Jinja2 templates for code generation
├── tests/              # Integration and unit tests
├── examples/           # Example conversations and use cases
└── agent.py            # Convenience launcher script
```

### Design Principles

1. **Knowledge Base + LLM Reasoning**: Structured data (JSON) for accuracy + Claude for flexibility
2. **Tool-Based Architecture**: Modular, testable, and extensible
3. **ReAct Pattern**: Agent reasons step-by-step, making decisions transparent
4. **Production-Grade Code**: Generated code follows best practices out of the box

## 🚀 Quick Start

### Prerequisites

- Python 3.10 or higher
- Anthropic API key ([get one here](https://console.anthropic.com/))

### Installation

```bash
# Clone the repository
git clone <repository-url>
cd api_agent

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate
# On Windows:
# venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env
# Edit .env and add your ANTHROPIC_API_KEY
```

### Usage

```bash
# Run the interactive CLI
python agent.py

# Or use the full path
python src/cli/cli.py
```

**Example Session:**

```
You> I want to send SMS messages to users

🤔 Thinking...

╭─ Agent Response ─────────────────────────────╮
│ I recommend Twilio for SMS messaging...     │
╰──────────────────────────────────────────────╯

┌─ Generated Code ─────────────────────────────┐
│ import os                                    │
│ from twilio.rest import Client              │
│ ...                                          │
└───────────────────────────────────────────────┘

You> Tell me more about authentication

You> /help    (show help)
You> /history (view conversation)
You> /exit    (exit)
```

**Example queries:**
- "I want to send SMS messages to users"
- "How do I accept credit card payments?"
- "Generate code to send Slack notifications"
- "Show me how to create GitHub issues programmatically"

## 🎓 Supported APIs

Currently supports 5 popular APIs:

| API | Use Cases | Auth Type |
|-----|-----------|-----------|
| **Stripe** | Payments, subscriptions, invoicing | API Key |
| **Twilio** | SMS, voice calls, WhatsApp | Account SID + Token |
| **SendGrid** | Transactional emails, marketing | API Key |
| **Slack** | Notifications, bot interactions | Bot Token |
| **GitHub** | Repository management, issues, PRs | Personal Access Token |

## 📚 Documentation

- **[Getting Started](docs/GETTING_STARTED.md)** - Setup and first run (5 minutes)
- **[Troubleshooting](docs/TROUBLESHOOTING.md)** - Common issues and solutions
- **[Examples](examples/README.md)** - Code examples and use cases
- **[Full Documentation](docs/README.md)** - Complete documentation index

### Module Documentation

- [Agent Architecture](src/agent/README.md) - ReAct pattern and design
- [Claude Integration](src/agent/CLAUDE_INTEGRATION.md) - Claude API details
- [System Prompts](src/agent/PROMPTS_GUIDE.md) - Prompt engineering
- [CLI Usage](src/cli/README.md) - Interactive terminal interface
- [Error Handling](src/utils/ERROR_HANDLING_GUIDE.md) - Error handling patterns
- [Testing Guide](tests/README.md) - Test suite and coverage

## 🧪 Development

### Running Tests

```bash
# Run all tests
python run_tests.py

# Run integration tests only
python run_tests.py --integration

# Run with coverage
python run_tests.py --coverage

# Fast (skip slow tests)
python run_tests.py --fast
```

### Running Examples

```bash
# Basic usage
python examples/basic_usage.py

# Multi-turn conversation
python examples/multi_turn_conversation.py

# Advanced features
python examples/advanced_usage.py

# Error handling
python examples/error_handling_demo.py
```

## 📖 How It Works

### The ReAct Pattern

This agent uses the **ReAct** (Reasoning + Acting) pattern:

1. **Thought**: Agent reasons about what to do next
2. **Action**: Agent uses a tool (fetch docs, match pattern, generate code)
3. **Observation**: Agent observes the result
4. **Repeat**: Until the task is complete

Example:
```
User: "I want to send SMS messages"

Thought: User needs SMS capability. Let me check which API supports this.
Action: Use pattern_matcher to find SMS APIs
Observation: Twilio matches - it's an SMS/voice API

Thought: Now I need to get documentation for Twilio SMS
Action: Use doc_fetcher to retrieve Twilio SMS docs
Observation: Retrieved authentication and SMS sending examples

Thought: I have enough info to generate code
Action: Use code_generator to create Python code
Observation: Code generated successfully

Response: [Returns working Twilio integration code]
```

## 🛠️ Technology Stack

- **LLM**: Anthropic Claude (Sonnet 4.5) for reasoning
- **Web Scraping**: BeautifulSoup4 + Requests
- **Code Generation**: Jinja2 templates
- **CLI**: Rich library for beautiful terminal output
- **Config**: python-dotenv for environment management

## 🗺️ Roadmap

Future enhancements:

- [ ] Support more APIs (OpenAI, AWS, Google Cloud)
- [ ] Multi-language support (JavaScript, Go, Ruby)
- [ ] Web interface (FastAPI + React)
- [ ] Code testing and validation
- [ ] Integration with IDE extensions
- [ ] Caching for frequently requested docs

## 📝 License

MIT License - See LICENSE file for details

## 🤝 Contributing

Contributions welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Add tests for new functionality
4. Ensure all tests pass
5. Submit a pull request

## ⚠️ Disclaimer

This agent generates code examples for educational purposes. Always review generated code before using in production. Test thoroughly and follow security best practices.

## 📧 Support

For issues or questions:
- Open an issue on GitHub
- Check the `examples/` directory for sample usage

---

**Built with ❤️ using Claude and Python**
