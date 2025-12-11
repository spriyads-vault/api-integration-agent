"""
Interactive Command-Line Interface for API Integration Agent

This module provides a beautiful, user-friendly terminal interface using the Rich library.
It implements a REPL (Read-Eval-Print Loop) pattern for interactive conversations with the agent.

Key Features:
- Rich terminal formatting with colors, panels, and syntax highlighting
- Interactive conversation mode with context preservation
- Command system (/help, /history, /clear, /exit)
- Error handling with helpful messages
- Graceful fallback to plain text if Rich unavailable
- Keyboard interrupt handling (Ctrl+C)

Design Pattern: REPL (Read-Eval-Print Loop)
    while running:
        1. READ: Get user input from prompt
        2. EVAL: Process with ClaudeAPIAgent
        3. PRINT: Display formatted response
        4. LOOP: Repeat until exit

Example Session:
    $ python src/cli/cli.py

    ╭──────────────────────────────────────────────╮
    │  🤖 API Integration Discovery Agent          │
    ╰──────────────────────────────────────────────╯

    You> I want to send SMS messages

    🤔 Thinking...

    ╭─ Agent Response ─────────────────────────────╮
    │ I recommend Twilio for SMS messaging...     │
    ╰──────────────────────────────────────────────╯

Usage:
    from src.cli.cli import InteractiveCLI

    cli = InteractiveCLI()
    cli.run()
"""

import os
import sys
import logging
from typing import Optional, Dict, Any, List
from datetime import datetime

# Try to import Rich - gracefully degrade if not available
try:
    from rich.console import Console
    from rich.panel import Panel
    from rich.markdown import Markdown
    from rich.syntax import Syntax
    from rich.table import Table
    from rich.prompt import Prompt
    from rich.text import Text
    from rich import print as rprint
    RICH_AVAILABLE = True
except ImportError:
    RICH_AVAILABLE = False
    # Fallback: use standard print
    print("⚠️  Rich library not available. Using plain text mode.")
    print("   Install with: pip install rich")

# Add project root to path for imports
from pathlib import Path
project_root = Path(__file__).parent.parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

# Import our agent
from src.agent.claude_agent import ClaudeAPIAgent, ClaudeAgentError

# Configure logging
logging.basicConfig(
    level=logging.WARNING,  # Only show warnings/errors in CLI
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class InteractiveCLI:
    """
    Interactive command-line interface for the API Integration Agent.

    This class manages the REPL loop, user interaction, and response formatting.
    It uses Rich for beautiful terminal output but falls back to plain text if unavailable.

    Attributes:
        agent: ClaudeAPIAgent instance for processing requests
        console: Rich Console for formatted output (if available)
        session_start: When this session started
        command_count: Number of commands processed in this session

    Commands:
        /help     - Display help information
        /history  - Show conversation history
        /clear    - Clear conversation history
        /exit     - Exit the CLI

    Natural language input is sent directly to the agent for processing.
    """

    # Version info
    VERSION = "1.0.0"
    APP_NAME = "API Integration Discovery Agent"

    # Color scheme (for Rich)
    COLOR_PRIMARY = "cyan"
    COLOR_SUCCESS = "green"
    COLOR_ERROR = "red"
    COLOR_WARNING = "yellow"
    COLOR_INFO = "blue"

    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize the interactive CLI.

        Args:
            api_key: Optional Anthropic API key (or use ANTHROPIC_API_KEY env var)

        Raises:
            ValueError: If API key is not provided and not in environment
        """
        # Initialize Rich console if available
        if RICH_AVAILABLE:
            self.console = Console()
        else:
            self.console = None

        # Initialize agent
        try:
            self.agent = ClaudeAPIAgent(api_key=api_key)
            logger.info("Agent initialized successfully")
        except ValueError as e:
            self._print_error(
                "Failed to initialize agent",
                str(e),
                "Set ANTHROPIC_API_KEY environment variable or pass api_key parameter"
            )
            raise

        # Session state
        self.session_start = datetime.now()
        self.command_count = 0
        self.running = False

    def run(self) -> None:
        """
        Start the interactive REPL loop.

        This is the main entry point that:
        1. Displays welcome screen
        2. Enters the REPL loop
        3. Processes user input
        4. Displays responses
        5. Handles exit gracefully

        The loop continues until the user types /exit or presses Ctrl+C.
        """
        # Display welcome screen
        self._display_welcome()

        # Set running flag
        self.running = True

        # REPL loop
        while self.running:
            try:
                # READ: Get user input
                user_input = self._get_user_input()

                # Skip empty input
                if not user_input or user_input.strip() == "":
                    continue

                # Increment command counter
                self.command_count += 1

                # Check if it's a command or a request
                if user_input.startswith('/'):
                    # EVAL: Process command
                    self._handle_command(user_input)
                else:
                    # EVAL: Process with agent
                    self._handle_request(user_input)

                # Add spacing between interactions
                self._print_separator()

            except KeyboardInterrupt:
                # Handle Ctrl+C gracefully
                self._handle_interrupt()
            except EOFError:
                # Handle Ctrl+D (end of file)
                self._handle_exit()
            except Exception as e:
                # Catch unexpected errors
                logger.error(f"Unexpected error in REPL loop: {e}", exc_info=True)
                self._print_error(
                    "Unexpected Error",
                    str(e),
                    "Please report this issue if it persists"
                )

    def _get_user_input(self) -> str:
        """
        Get input from the user with a formatted prompt.

        Returns:
            User's input string

        Uses Rich Prompt if available, otherwise uses standard input().
        """
        if RICH_AVAILABLE:
            # Use Rich prompt with styling
            return Prompt.ask(
                f"[bold {self.COLOR_PRIMARY}]You[/]",
                default=""
            ).strip()
        else:
            # Fallback to standard input
            return input("You> ").strip()

    def _handle_request(self, user_request: str) -> None:
        """
        Handle a natural language request from the user.

        This sends the request to the agent and displays the response.

        Args:
            user_request: Natural language request from user

        Flow:
            1. Show "thinking" indicator
            2. Send to agent for processing
            3. Display formatted response
            4. Handle any errors
        """
        # Show thinking indicator
        self._show_thinking()

        try:
            # Process with agent
            response = self.agent.process_request(user_request)

            # Display response
            self._display_response(response)

        except ClaudeAgentError as e:
            # Handle agent-specific errors
            self._print_error(
                "Agent Error",
                str(e),
                "Try rephrasing your request or check your API key"
            )
        except Exception as e:
            # Handle unexpected errors
            logger.error(f"Error processing request: {e}", exc_info=True)
            self._print_error(
                "Processing Error",
                str(e),
                "Please try again or rephrase your request"
            )

    def _handle_command(self, command: str) -> None:
        """
        Handle a CLI command (starts with /).

        Args:
            command: Command string (e.g., "/help", "/exit")

        Supported commands:
            /help     - Show help
            /history  - Show conversation history
            /clear    - Clear conversation
            /exit     - Exit CLI
        """
        command = command.lower().strip()

        if command == "/help":
            self._display_help()

        elif command == "/history":
            self._display_history()

        elif command == "/clear":
            self._clear_history()

        elif command in ["/exit", "/quit", "/q"]:
            self._handle_exit()

        else:
            # Unknown command
            self._print_warning(
                f"Unknown command: {command}",
                "Type /help to see available commands"
            )

    def _display_welcome(self) -> None:
        """
        Display the welcome screen when CLI starts.

        Shows:
        - App name and version
        - Powered by information
        - Available commands
        - Quick start tips
        """
        if RICH_AVAILABLE:
            # Rich formatted welcome
            welcome_text = f"""
[bold cyan]🤖 {self.APP_NAME}[/]

[dim]Powered by Claude Sonnet 4.5 • Version {self.VERSION}[/]

[bold]Available Commands:[/]
  • Type your request in natural language
  • [cyan]/help[/]    - Show detailed help
  • [cyan]/history[/] - View conversation history
  • [cyan]/clear[/]   - Clear conversation
  • [cyan]/exit[/]    - Exit the agent

[bold green]💡 Quick Start:[/]
  Try: "I want to send SMS messages"
  Or:  "Help me integrate payment processing"
"""

            panel = Panel(
                welcome_text,
                border_style=self.COLOR_PRIMARY,
                padding=(1, 2)
            )

            self.console.print()
            self.console.print(panel)
            self.console.print()

        else:
            # Plain text welcome
            print("\n" + "=" * 60)
            print(f"  🤖 {self.APP_NAME}")
            print(f"  Version {self.VERSION}")
            print("=" * 60)
            print("\nAvailable Commands:")
            print("  • Type your request in natural language")
            print("  • /help    - Show help")
            print("  • /history - View conversation history")
            print("  • /clear   - Clear conversation")
            print("  • /exit    - Exit the agent")
            print("\n💡 Try: 'I want to send SMS messages'")
            print()

    def _display_help(self) -> None:
        """
        Display detailed help information.

        Shows:
        - How to use the agent
        - Available commands
        - Example requests
        - Tips and tricks
        """
        help_text = """
# How to Use

Simply type your request in natural language. The agent will:
1. Understand your requirements
2. Find the right API
3. Fetch current documentation
4. Generate production-ready code

## Example Requests

**Payment Processing:**
- "I want to accept credit card payments"
- "Help me integrate Stripe"

**Communication:**
- "I need to send SMS messages"
- "How do I send emails to users?"

**Automation:**
- "I want to post messages to Slack"
- "Help me integrate with GitHub webhooks"

## Commands

- `/help` - Show this help message
- `/history` - View your conversation history
- `/clear` - Clear conversation and start fresh
- `/exit` - Exit the agent

## Tips

✅ Be specific about your use case
✅ Ask follow-up questions for clarification
✅ Request code examples or explanations

The agent maintains context, so you can have natural conversations!
"""

        if RICH_AVAILABLE:
            md = Markdown(help_text)
            panel = Panel(
                md,
                title="[bold]Help & Usage Guide[/]",
                border_style=self.COLOR_INFO,
                padding=(1, 2)
            )
            self.console.print()
            self.console.print(panel)
            self.console.print()
        else:
            print("\n" + "=" * 60)
            print("  Help & Usage Guide")
            print("=" * 60)
            print(help_text)
            print()

    def _display_history(self) -> None:
        """
        Display the conversation history.

        Shows all previous interactions in this session.
        """
        history = self.agent.get_conversation_history()

        if not history:
            self._print_info("No conversation history yet. Start by asking a question!")
            return

        if RICH_AVAILABLE:
            # Create a table for history
            table = Table(
                title="Conversation History",
                show_header=True,
                header_style=f"bold {self.COLOR_PRIMARY}",
                border_style=self.COLOR_PRIMARY
            )

            table.add_column("#", style="dim", width=4)
            table.add_column("Role", width=10)
            table.add_column("Content", width=80)
            table.add_column("Time", style="dim", width=12)

            for idx, entry in enumerate(history, 1):
                role = entry['role'].capitalize()
                content = entry['content']

                # Truncate long content
                if len(content) > 200:
                    content = content[:200] + "..."

                # Format timestamp
                timestamp = entry.get('timestamp', '')
                if timestamp:
                    try:
                        dt = datetime.fromisoformat(timestamp)
                        time_str = dt.strftime("%H:%M:%S")
                    except:
                        time_str = ""
                else:
                    time_str = ""

                # Color code by role
                if role.lower() == 'user':
                    role_style = self.COLOR_PRIMARY
                else:
                    role_style = self.COLOR_SUCCESS

                table.add_row(
                    str(idx),
                    f"[{role_style}]{role}[/]",
                    content,
                    time_str
                )

            self.console.print()
            self.console.print(table)
            self.console.print()

        else:
            # Plain text history
            print("\n" + "=" * 60)
            print("  Conversation History")
            print("=" * 60)

            for idx, entry in enumerate(history, 1):
                role = entry['role'].capitalize()
                content = entry['content']

                # Truncate long content
                if len(content) > 200:
                    content = content[:200] + "..."

                print(f"\n{idx}. {role}:")
                print(f"   {content}")

            print()

    def _clear_history(self) -> None:
        """
        Clear the conversation history and start fresh.
        """
        self.agent.clear_history()
        self._print_success("Conversation history cleared! Starting fresh.")

    def _display_response(self, response: str) -> None:
        """
        Display the agent's response with formatting.

        Args:
            response: Agent's response text

        This method:
        1. Detects code blocks in the response
        2. Applies syntax highlighting
        3. Formats the output nicely
        """
        if RICH_AVAILABLE:
            # Check if response contains code
            if "```python" in response or "```" in response:
                # Split response into text and code parts
                self._display_response_with_code(response)
            else:
                # Display as markdown
                panel = Panel(
                    Markdown(response),
                    title="[bold green]✨ Agent Response[/]",
                    border_style=self.COLOR_SUCCESS,
                    padding=(1, 2)
                )
                self.console.print()
                self.console.print(panel)
                self.console.print()

        else:
            # Plain text response
            print("\n" + "-" * 60)
            print("Agent Response:")
            print("-" * 60)
            print(response)
            print()

    def _display_response_with_code(self, response: str) -> None:
        """
        Display response that contains code blocks with syntax highlighting.

        Args:
            response: Response containing code blocks

        Extracts code blocks and applies Python syntax highlighting.
        """
        # Split on code blocks
        parts = response.split("```")

        for idx, part in enumerate(parts):
            if idx % 2 == 0:
                # Text part
                if part.strip():
                    if RICH_AVAILABLE:
                        self.console.print(Markdown(part.strip()))
                    else:
                        print(part.strip())
            else:
                # Code part
                # Remove language identifier if present
                code = part
                if code.startswith("python\n"):
                    code = code[7:]
                elif code.startswith("python "):
                    code = code[7:]

                if RICH_AVAILABLE:
                    syntax = Syntax(
                        code.strip(),
                        "python",
                        theme="monokai",
                        line_numbers=True,
                        word_wrap=True
                    )

                    panel = Panel(
                        syntax,
                        title="[bold cyan]📝 Generated Code[/]",
                        border_style=self.COLOR_INFO,
                        padding=(1, 1)
                    )

                    self.console.print()
                    self.console.print(panel)
                else:
                    print("\n--- Generated Code ---")
                    print(code.strip())
                    print("--- End Code ---\n")

    def _show_thinking(self) -> None:
        """
        Show a "thinking" indicator while agent processes request.

        This provides feedback to the user that their request is being processed.
        """
        if RICH_AVAILABLE:
            self.console.print(f"\n[bold {self.COLOR_WARNING}]🤔 Thinking...[/]\n")
        else:
            print("\n🤔 Thinking...\n")

    def _print_success(self, message: str) -> None:
        """Print a success message."""
        if RICH_AVAILABLE:
            self.console.print(f"[bold {self.COLOR_SUCCESS}]✓ {message}[/]")
        else:
            print(f"✓ {message}")

    def _print_info(self, message: str) -> None:
        """Print an info message."""
        if RICH_AVAILABLE:
            self.console.print(f"[{self.COLOR_INFO}]ℹ {message}[/]")
        else:
            print(f"ℹ {message}")

    def _print_warning(self, title: str, message: str) -> None:
        """Print a warning message."""
        if RICH_AVAILABLE:
            panel = Panel(
                message,
                title=f"[bold {self.COLOR_WARNING}]⚠️  {title}[/]",
                border_style=self.COLOR_WARNING,
                padding=(1, 2)
            )
            self.console.print()
            self.console.print(panel)
            self.console.print()
        else:
            print(f"\n⚠️  {title}")
            print(f"   {message}\n")

    def _print_error(self, title: str, error: str, suggestion: Optional[str] = None) -> None:
        """
        Print an error message with optional suggestion.

        Args:
            title: Error title
            error: Error message
            suggestion: Optional suggestion for fixing the error
        """
        if RICH_AVAILABLE:
            error_text = f"[bold]Error:[/] {error}"
            if suggestion:
                error_text += f"\n\n[bold]Suggestion:[/] {suggestion}"

            panel = Panel(
                error_text,
                title=f"[bold {self.COLOR_ERROR}]❌ {title}[/]",
                border_style=self.COLOR_ERROR,
                padding=(1, 2)
            )
            self.console.print()
            self.console.print(panel)
            self.console.print()
        else:
            print(f"\n❌ {title}")
            print(f"   Error: {error}")
            if suggestion:
                print(f"   Suggestion: {suggestion}")
            print()

    def _print_separator(self) -> None:
        """Print a visual separator between interactions."""
        if RICH_AVAILABLE:
            self.console.print()
        else:
            print()

    def _handle_interrupt(self) -> None:
        """
        Handle Ctrl+C keyboard interrupt gracefully.

        Asks user if they want to exit or continue.
        """
        if RICH_AVAILABLE:
            self.console.print(f"\n[{self.COLOR_WARNING}]⚠️  Interrupted[/]")
        else:
            print("\n⚠️  Interrupted")

        try:
            if RICH_AVAILABLE:
                choice = Prompt.ask(
                    "Do you want to exit?",
                    choices=["y", "n"],
                    default="n"
                )
            else:
                choice = input("Do you want to exit? (y/n) [n]: ").strip().lower() or "n"

            if choice == "y":
                self._handle_exit()
            else:
                self._print_info("Continuing...")
                self._print_separator()

        except (KeyboardInterrupt, EOFError):
            # Double Ctrl+C or Ctrl+D = force exit
            self._handle_exit()

    def _handle_exit(self) -> None:
        """
        Handle exit gracefully.

        Displays session stats and exits cleanly.
        """
        # Calculate session duration
        session_duration = datetime.now() - self.session_start
        minutes = int(session_duration.total_seconds() / 60)
        seconds = int(session_duration.total_seconds() % 60)

        # Display goodbye message
        if RICH_AVAILABLE:
            goodbye_text = f"""
[bold]Session Summary[/]

• Commands processed: [cyan]{self.command_count}[/]
• Session duration: [cyan]{minutes}m {seconds}s[/]
• Conversation turns: [cyan]{len(self.agent.get_conversation_history())}[/]

[bold green]Thank you for using {self.APP_NAME}![/]
[dim]Come back soon! 👋[/]
"""

            panel = Panel(
                goodbye_text,
                border_style=self.COLOR_PRIMARY,
                padding=(1, 2)
            )

            self.console.print()
            self.console.print(panel)
            self.console.print()

        else:
            print("\n" + "=" * 60)
            print("  Session Summary")
            print("=" * 60)
            print(f"  Commands processed: {self.command_count}")
            print(f"  Session duration: {minutes}m {seconds}s")
            print(f"  Conversation turns: {len(self.agent.get_conversation_history())}")
            print()
            print(f"  Thank you for using {self.APP_NAME}!")
            print("  Come back soon! 👋")
            print()

        # Set running flag to False
        self.running = False

        # Exit cleanly
        sys.exit(0)


# ============================================================================
# Main Entry Point
# ============================================================================

def main():
    """
    Main entry point for the CLI.

    This function:
    1. Checks for API key
    2. Creates CLI instance
    3. Starts the REPL loop
    4. Handles any startup errors
    """
    # Check for API key
    if not os.getenv('ANTHROPIC_API_KEY'):
        print("\n❌ Error: ANTHROPIC_API_KEY environment variable not set")
        print("\nTo use this agent:")
        print("1. Get an API key from https://console.anthropic.com/")
        print("2. Set environment variable: export ANTHROPIC_API_KEY=your-key")
        print("3. Run again: python src/cli/cli.py\n")
        sys.exit(1)

    try:
        # Create and run CLI
        cli = InteractiveCLI()
        cli.run()

    except ValueError as e:
        print(f"\n❌ Configuration Error: {e}\n")
        sys.exit(1)

    except Exception as e:
        print(f"\n❌ Unexpected Error: {e}")
        logger.error("Fatal error in CLI", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
