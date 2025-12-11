# Interactive CLI

Beautiful command-line interface for the API Integration Discovery Agent.

## Features

- 🎨 **Rich Terminal Formatting**: Colors, panels, syntax highlighting
- 💬 **Interactive Conversations**: Maintains context across questions
- 📊 **Progress Indicators**: Shows when agent is thinking
- 🎯 **Command System**: Built-in commands for common tasks
- ⌨️  **Keyboard Shortcuts**: Graceful Ctrl+C handling
- 📝 **Conversation History**: View and manage past interactions
- 🔄 **Graceful Degradation**: Works even without Rich library

## Quick Start

### Run the CLI

```bash
# Set your API key
export ANTHROPIC_API_KEY=your-api-key-here

# Run the CLI
python src/cli/cli.py
```

### Example Session

```
╭──────────────────────────────────────────────╮
│  🤖 API Integration Discovery Agent          │
│                                              │
│  Powered by Claude • v1.0.0                  │
╰──────────────────────────────────────────────╯

You> I want to send SMS messages

🤔 Thinking...

╭─ Agent Response ─────────────────────────────╮
│ I recommend Twilio for SMS messaging...     │
╰──────────────────────────────────────────────╯

┌─ Generated Code ─────────────────────────────┐
│ import os                                    │
│ from twilio.rest import Client              │
│ ...                                          │
└───────────────────────────────────────────────┘

You> How do I authenticate?

🤔 Thinking...

╭─ Agent Response ─────────────────────────────╮
│ Twilio uses API keys for authentication...  │
╰──────────────────────────────────────────────╯

You> /exit

╭──────────────────────────────────────────────╮
│ Session Summary                              │
│                                              │
│ • Commands processed: 2                      │
│ • Session duration: 3m 24s                   │
│ • Conversation turns: 4                      │
│                                              │
│ Thank you for using API Integration Agent!   │
│ Come back soon! 👋                           │
╰──────────────────────────────────────────────╯
```

## Commands

### Natural Language Requests

Simply type your request:

```
You> I want to accept credit card payments
You> Help me integrate Stripe
You> I need to send emails to users
You> How do I post messages to Slack?
```

The agent maintains context, so follow-up questions work naturally:

```
You> I want to send SMS
You> Tell me more about authentication  (← Agent remembers we're talking about SMS)
You> Show me an example with error handling
```

### Built-in Commands

All commands start with `/`:

| Command | Description | Example |
|---------|-------------|---------|
| `/help` | Show help information | `/help` |
| `/history` | View conversation history | `/history` |
| `/clear` | Clear conversation and start fresh | `/clear` |
| `/exit` | Exit the CLI | `/exit` |

**Aliases:**
- `/exit` = `/quit` = `/q`

## Features in Detail

### 1. Rich Formatting

**What you get with Rich:**
- Colored text and syntax highlighting
- Beautiful panels and borders
- Progress indicators
- Markdown rendering
- Code syntax highlighting with line numbers
- Tables for structured data

**Without Rich (fallback):**
- Plain text output
- Still fully functional
- All features work

**To get Rich formatting:**
```bash
pip install rich
```

### 2. Conversation History

The agent remembers everything in the current session:

```
You> I want to send SMS
Agent> I recommend Twilio...

You> How does authentication work?
Agent> For Twilio (from our earlier discussion)...
```

**View history:**
```
You> /history

╭─ Conversation History ────────────────────╮
│ #  Role    Content                  Time  │
│ 1  User    I want to send SMS       10:30 │
│ 2  Agent   I recommend Twilio...    10:31 │
│ 3  User    How does auth work?      10:32 │
│ 4  Agent   Twilio uses API keys...  10:33 │
╰────────────────────────────────────────────╯
```

**Clear history:**
```
You> /clear
✓ Conversation history cleared! Starting fresh.
```

### 3. Error Handling

Errors are displayed beautifully with helpful suggestions:

```
╭─ ❌ API Error ────────────────────────────╮
│                                           │
│ Error: Invalid API key                    │
│                                           │
│ Suggestion: Check ANTHROPIC_API_KEY      │
│             environment variable          │
│                                           │
╰───────────────────────────────────────────╯
```

**Common errors:**
- Missing API key → Tells you how to set it
- Network issues → Suggests checking connection
- Rate limits → Suggests waiting
- Tool failures → Shows what went wrong

### 4. Keyboard Shortcuts

**Ctrl+C (Interrupt):**
```
^C
⚠️  Interrupted
Do you want to exit? (y/n) [n]: n
ℹ Continuing...
```

**Ctrl+D (EOF):**
- Immediately exits cleanly
- Shows session summary

**Double Ctrl+C:**
- Force exit without prompt

### 5. Code Highlighting

Python code in responses is automatically highlighted:

```
┌─ 📝 Generated Code ──────────────────────────┐
│  1 │ import os                                │
│  2 │ from twilio.rest import Client           │
│  3 │                                          │
│  4 │ def send_sms(to: str, message: str):    │
│  5 │     client = Client(                     │
│  6 │         os.getenv("TWILIO_ACCOUNT_SID"), │
│  7 │         os.getenv("TWILIO_AUTH_TOKEN")   │
│  8 │     )                                    │
└───────────────────────────────────────────────┘
```

**Features:**
- Line numbers
- Syntax highlighting
- Word wrap for long lines
- Monokai color scheme

### 6. Session Management

At exit, see your session stats:

```
╭─ Session Summary ────────────────────────────╮
│                                              │
│ • Commands processed: 5                      │
│ • Session duration: 8m 42s                   │
│ • Conversation turns: 10                     │
│                                              │
│ Thank you for using API Integration Agent!   │
│ Come back soon! 👋                           │
╰──────────────────────────────────────────────╯
```

## Architecture

### REPL Pattern

```python
while running:
    # 1. READ: Get user input
    user_input = get_input()

    # 2. EVAL: Process
    if user_input.startswith('/'):
        handle_command()  # Internal command
    else:
        response = agent.process_request()  # Claude agent

    # 3. PRINT: Display result
    display_response()

    # 4. LOOP: Continue
```

### Component Structure

```
InteractiveCLI
├── Session Management
│   ├── Agent instance (ClaudeAPIAgent)
│   ├── Conversation history
│   └── Session metadata
│
├── Input Handling
│   ├── Rich Prompt (with fallback)
│   ├── Command parsing
│   └── Keyboard interrupt handling
│
├── Display Components
│   ├── Welcome screen
│   ├── Response formatter
│   ├── Code highlighter
│   ├── Error display
│   ├── History viewer
│   └── Help screen
│
└── Commands
    ├── /help - Help display
    ├── /history - History viewer
    ├── /clear - Clear history
    └── /exit - Clean exit
```

## Usage Examples

### Programmatic Usage

```python
from src.cli import InteractiveCLI

# Create CLI instance
cli = InteractiveCLI(api_key="your-key")

# Run interactive loop
cli.run()
```

### With Custom Configuration

```python
import os
os.environ['ANTHROPIC_API_KEY'] = 'your-key'

from src.cli import InteractiveCLI

cli = InteractiveCLI()
cli.run()
```

### Import as Module

```python
python -m src.cli.cli
```

## Customization

### Changing Colors

Edit the color scheme in `cli.py`:

```python
class InteractiveCLI:
    COLOR_PRIMARY = "cyan"      # Main UI color
    COLOR_SUCCESS = "green"     # Success messages
    COLOR_ERROR = "red"         # Error messages
    COLOR_WARNING = "yellow"    # Warnings
    COLOR_INFO = "blue"         # Info messages
```

Available colors: black, red, green, yellow, blue, magenta, cyan, white

### Changing Welcome Screen

Edit `_display_welcome()` method:

```python
def _display_welcome(self):
    welcome_text = """
    Your custom welcome message here!
    """
    # ... rest of method
```

### Adding New Commands

1. Add command handling in `_handle_command()`:

```python
def _handle_command(self, command: str):
    # ... existing commands ...

    elif command == "/mycommand":
        self._handle_my_command()
```

2. Add your handler method:

```python
def _handle_my_command(self):
    """Handle your custom command."""
    # Your implementation
    self._print_success("Custom command executed!")
```

3. Update help text in `_display_help()`

### Disabling Rich

To force plain text mode:

```python
# At the top of cli.py
RICH_AVAILABLE = False
```

Or don't install Rich:
```bash
pip uninstall rich
```

## Troubleshooting

### "ANTHROPIC_API_KEY not set"

**Solution:**
```bash
export ANTHROPIC_API_KEY=sk-ant-xxxxxxxxxxxxx
```

Or add to `.env` file:
```
ANTHROPIC_API_KEY=sk-ant-xxxxxxxxxxxxx
```

### "Module 'rich' not found"

**Solution:**
```bash
pip install rich
```

The CLI will work in plain text mode without Rich, but it's recommended for the best experience.

### "Import Error: No module named 'src'"

**Solution:**
Run from project root:
```bash
cd /path/to/api_agent
python src/cli/cli.py
```

### Colors not showing

**Possible causes:**
1. Terminal doesn't support colors
2. Running in non-interactive mode
3. Rich not installed

**Solution:**
- Use a modern terminal (iTerm2, Windows Terminal, etc.)
- Install Rich: `pip install rich`

### Ctrl+C doesn't work

**Solution:**
Press Ctrl+C twice to force exit

## Performance

**Startup Time:**
- With Rich: ~200-300ms
- Without Rich: ~100-150ms

**Memory Usage:**
- Base: ~50MB
- With conversation history: +10MB per 100 turns

**Latency:**
- User input → Display: <10ms
- Agent processing: 5-15 seconds (depends on Claude API)

## Next Steps

After the CLI is working, we'll add:

**Step 10:** End-to-end integration tests
**Step 11:** Comprehensive error handling
**Step 12:** Documentation and examples

## Resources

- [Rich Documentation](https://rich.readthedocs.io/)
- [Click CLI Framework](https://click.palletsprojects.com/) (alternative approach)
- [Prompt Toolkit](https://python-prompt-toolkit.readthedocs.io/) (advanced CLI features)
