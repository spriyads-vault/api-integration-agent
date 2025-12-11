"""
Claude-Powered API Integration Agent

This module extends the base agent with Claude API integration for true LLM reasoning.
It replaces rule-based decision making with Claude's intelligent reasoning capabilities.

Key Features:
- Claude API for natural language reasoning
- Tool calling for dynamic tool usage
- Conversation management with Claude's message format
- Streaming support for real-time responses
- Comprehensive error handling for API failures

This is the Step 8 enhancement that brings the agent to life!

Example usage:
    >>> agent = ClaudeAPIAgent(api_key="your-key")
    >>> response = agent.process_request("I want to send SMS messages")
    >>> print(response)
    "I recommend Twilio for SMS. Here's production-ready code..."
"""

import os
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime

# Import Anthropic SDK
try:
    import anthropic
    from anthropic import Anthropic
except ImportError:
    raise ImportError(
        "Anthropic SDK not installed. Install with: pip install anthropic"
    )

# Import prompts and base agent
from src.agent.prompts import (
    get_system_prompt,
    get_tool_descriptions,
    get_prompt_version
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class ClaudeAgentError(Exception):
    """Custom exception for Claude agent errors."""
    pass


class ClaudeAPIAgent:
    """
    API Integration Agent powered by Claude.

    This agent uses Claude's advanced reasoning capabilities to:
    1. Understand user intent
    2. Decide which tools to use
    3. Process tool results
    4. Generate comprehensive responses

    The agent implements the ReAct pattern with Claude making all decisions.

    Attributes:
        client: Anthropic API client
        model: Claude model to use
        max_tokens: Maximum tokens for responses
        conversation_history: Full conversation with Claude
        tools: Available tool functions
        system_prompt: Prompt defining agent behavior
    """

    def __init__(
        self,
        api_key: Optional[str] = None,
        model: str = "claude-sonnet-4-5-20250929",
        max_tokens: int = 4096,
        max_iterations: int = 10
    ):
        """
        Initialize the Claude-powered agent.

        Args:
            api_key: Anthropic API key (or set ANTHROPIC_API_KEY env var)
            model: Claude model to use
            max_tokens: Maximum tokens for responses
            max_iterations: Maximum ReAct loop iterations

        Raises:
            ValueError: If API key is not provided
        """
        # Get API key
        self.api_key = api_key or os.getenv('ANTHROPIC_API_KEY')
        if not self.api_key:
            raise ValueError(
                "Anthropic API key required. "
                "Provide via api_key parameter or ANTHROPIC_API_KEY environment variable."
            )

        # Initialize Anthropic client
        self.client = Anthropic(api_key=self.api_key)
        self.model = model
        self.max_tokens = max_tokens
        self.max_iterations = max_iterations

        # Load prompts
        self.system_prompt = get_system_prompt()
        self.tool_descriptions = get_tool_descriptions()
        self.prompt_version = get_prompt_version()

        # Conversation state
        self.conversation_history: List[Dict[str, Any]] = []
        self.current_messages: List[Dict[str, Any]] = []

        # Tool registry
        self.tools = {
            'pattern_matcher': None,
            'doc_fetcher': None,
            'code_generator': None
        }

        logger.info(
            f"Claude Agent initialized: model={model}, "
            f"max_tokens={max_tokens}, prompt_version={self.prompt_version}"
        )

    def _load_tools(self) -> None:
        """
        Lazy-load tools when needed.

        Same lazy loading strategy as base agent to avoid circular imports
        and improve startup time.
        """
        if self.tools['pattern_matcher'] is None:
            logger.debug("Loading tools...")

            # Add project root to path
            import sys
            from pathlib import Path
            project_root = Path(__file__).parent.parent.parent
            if str(project_root) not in sys.path:
                sys.path.insert(0, str(project_root))

            # Import tools
            from src.tools.pattern_matcher import match_use_case_to_api
            from src.tools.doc_fetcher import fetch_api_docs
            from src.generators.python_generator import PythonCodeGenerator

            self.tools['pattern_matcher'] = match_use_case_to_api
            self.tools['doc_fetcher'] = fetch_api_docs
            self.tools['code_generator'] = PythonCodeGenerator()

            logger.debug("Tools loaded successfully")

    def _execute_tool(self, tool_name: str, tool_input: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute a tool and return its result.

        This is called when Claude requests a tool use.

        Args:
            tool_name: Name of the tool to execute
            tool_input: Parameters for the tool

        Returns:
            Tool execution result

        Raises:
            ClaudeAgentError: If tool execution fails
        """
        logger.info(f"Executing tool: {tool_name} with input: {tool_input}")

        # Ensure tools are loaded
        self._load_tools()

        try:
            if tool_name == 'pattern_matcher':
                result = self.tools['pattern_matcher'](**tool_input)
                return result

            elif tool_name == 'doc_fetcher':
                result = self.tools['doc_fetcher'](**tool_input)
                return result

            elif tool_name == 'code_generator':
                result = self.tools['code_generator'].generate_integration_code(**tool_input)
                return result

            else:
                raise ClaudeAgentError(f"Unknown tool: {tool_name}")

        except Exception as e:
            logger.error(f"Tool execution failed: {e}", exc_info=True)
            # Return error in structured format
            return {
                'success': False,
                'error': str(e),
                'tool_name': tool_name
            }

    def _format_tool_result(self, result: Dict[str, Any]) -> str:
        """
        Format tool result for Claude.

        Converts our structured tool results into text that Claude can understand.

        Args:
            result: Tool execution result

        Returns:
            Formatted string representation
        """
        import json

        # Convert result to JSON string for Claude
        # Claude understands structured data best in JSON format
        try:
            return json.dumps(result, indent=2, default=str)
        except Exception as e:
            logger.warning(f"Failed to JSON serialize result: {e}")
            return str(result)

    def _add_to_history(self, role: str, content: Any, metadata: Optional[Dict] = None) -> None:
        """
        Add interaction to conversation history.

        Args:
            role: Who said this ("user", "assistant", "system")
            content: What was said
            metadata: Additional context
        """
        entry = {
            'role': role,
            'content': content,
            'timestamp': datetime.now().isoformat(),
            'metadata': metadata or {}
        }

        self.conversation_history.append(entry)

    def process_request(self, user_request: str) -> str:
        """
        Process a user request using Claude's ReAct reasoning.

        This is the main entry point that implements the full ReAct loop
        with Claude making all decisions.

        Args:
            user_request: Natural language request from user

        Returns:
            Agent's response string

        The ReAct loop with Claude:
            1. Send user request + conversation to Claude
            2. Claude decides: use tool or respond
            3. If tool use: execute tool, send result back to Claude
            4. If response: return to user
            5. Repeat until Claude finishes (max: max_iterations)
        """
        logger.info(f"Processing request: '{user_request}'")

        # Add user message to history
        self._add_to_history('user', user_request)

        # Initialize messages for this request
        self.current_messages = [
            {"role": "user", "content": user_request}
        ]

        # ReAct loop with Claude
        for iteration in range(self.max_iterations):
            logger.info(f"Claude ReAct iteration {iteration + 1}/{self.max_iterations}")

            try:
                # Call Claude API
                response = self.client.messages.create(
                    model=self.model,
                    max_tokens=self.max_tokens,
                    system=self.system_prompt,
                    tools=self.tool_descriptions,
                    messages=self.current_messages
                )

                logger.info(f"Claude response: stop_reason={response.stop_reason}")

                # Add Claude's response to messages
                self.current_messages.append({
                    "role": "assistant",
                    "content": response.content
                })

                # Check stop reason
                if response.stop_reason == "end_turn":
                    # Claude finished - extract text response
                    response_text = self._extract_text_from_response(response)
                    self._add_to_history('assistant', response_text)
                    logger.info("Request processing complete")
                    return response_text

                elif response.stop_reason == "tool_use":
                    # Claude wants to use tools
                    tool_uses = [
                        block for block in response.content
                        if block.type == "tool_use"
                    ]

                    logger.info(f"Claude requested {len(tool_uses)} tool use(s)")

                    # Execute all requested tools
                    tool_results = []
                    for tool_use in tool_uses:
                        # Execute tool
                        result = self._execute_tool(
                            tool_use.name,
                            tool_use.input
                        )

                        # Format result for Claude
                        formatted_result = self._format_tool_result(result)

                        # Add to tool results
                        tool_results.append({
                            "type": "tool_result",
                            "tool_use_id": tool_use.id,
                            "content": formatted_result
                        })

                        logger.info(f"Tool {tool_use.name} executed successfully")

                    # Send tool results back to Claude
                    self.current_messages.append({
                        "role": "user",
                        "content": tool_results
                    })

                    # Continue loop - Claude will process results

                elif response.stop_reason == "max_tokens":
                    logger.warning("Hit max tokens limit")
                    response_text = self._extract_text_from_response(response)
                    response_text += "\n\n(Response truncated due to length limit)"
                    return response_text

                else:
                    logger.warning(f"Unexpected stop_reason: {response.stop_reason}")
                    response_text = self._extract_text_from_response(response)
                    return response_text

            except anthropic.APIError as e:
                logger.error(f"Anthropic API error: {e}", exc_info=True)
                return f"I encountered an API error: {str(e)}. Please try again."

            except Exception as e:
                logger.error(f"Unexpected error: {e}", exc_info=True)
                return f"I encountered an unexpected error: {str(e)}"

        # Hit max iterations
        logger.warning("Reached maximum iterations")
        return (
            "I reached the maximum number of reasoning steps. "
            "Please try breaking your request into smaller parts."
        )

    def _extract_text_from_response(self, response) -> str:
        """
        Extract text content from Claude's response.

        Claude's response can contain multiple content blocks.
        This extracts all text blocks and combines them.

        Args:
            response: Claude API response

        Returns:
            Combined text string
        """
        text_blocks = [
            block.text for block in response.content
            if block.type == "text"
        ]

        return "\n\n".join(text_blocks) if text_blocks else ""

    def get_conversation_history(self) -> List[Dict[str, Any]]:
        """
        Get the full conversation history.

        Returns:
            List of conversation entries
        """
        return self.conversation_history.copy()

    def clear_history(self) -> None:
        """
        Clear conversation history.

        Useful for starting a fresh conversation.
        """
        logger.info("Clearing conversation history")
        self.conversation_history.clear()
        self.current_messages.clear()


# ============================================================================
# Testing and Development Code
# ============================================================================

if __name__ == "__main__":
    """
    Test the Claude-powered agent.

    Note: Requires ANTHROPIC_API_KEY environment variable to be set.
    """
    print("=" * 80)
    print("Claude-Powered API Integration Agent - Demo")
    print("=" * 80)
    print()

    # Check for API key
    if not os.getenv('ANTHROPIC_API_KEY'):
        print("❌ ANTHROPIC_API_KEY environment variable not set")
        print()
        print("To run this demo:")
        print("1. Get an API key from https://console.anthropic.com/")
        print("2. Set environment variable: export ANTHROPIC_API_KEY=your-key")
        print("3. Run again: python src/agent/claude_agent.py")
        exit(1)

    # Create agent
    print("Creating Claude-powered agent...")
    try:
        agent = ClaudeAPIAgent()
        print("✅ Agent created successfully\n")
    except Exception as e:
        print(f"❌ Failed to create agent: {e}")
        exit(1)

    # Test request
    test_request = "I want to send SMS messages to users when they sign up"

    print(f"Request: {test_request}")
    print("=" * 80)
    print()

    try:
        response = agent.process_request(test_request)
        print("Agent Response:")
        print("-" * 80)
        print(response)
        print()

        # Show conversation history
        history = agent.get_conversation_history()
        print(f"\nConversation history: {len(history)} entries")

    except Exception as e:
        print(f"❌ Error: {e}")

    print("\n" + "=" * 80)
    print("Demo complete!")
    print("=" * 80)
