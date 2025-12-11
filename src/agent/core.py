"""
Agent Core - ReAct Loop Implementation

This module implements the central agent that orchestrates all tools using the ReAct pattern.
ReAct (Reasoning + Acting) allows the agent to:
1. Think about what to do next
2. Use tools to gather information
3. Observe results
4. Iterate until task is complete

The agent is the "brain" that combines:
- Pattern matcher (finds right API)
- Doc fetcher (gets current documentation)
- Code generator (creates integration code)

Architecture:
- Maintains conversation history for context
- Implements ReAct loop for autonomous operation
- Tool-based architecture for extensibility
- Structured logging for debugging

Example usage:
    >>> agent = APIIntegrationAgent()
    >>> response = agent.process_request("I want to send SMS messages")
    >>> print(response)
    "I recommend Twilio for SMS. Here's the code: ..."

Note: This is a simplified agent core for Step 6.
Step 8 will add Claude API integration for full LLM reasoning.
"""

import logging
from typing import Dict, List, Optional, Any
from datetime import datetime

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class AgentError(Exception):
    """Custom exception for agent-related errors."""
    pass


class APIIntegrationAgent:
    """
    Main agent class that orchestrates API integration tasks.

    This agent uses the ReAct (Reasoning + Acting) pattern to:
    1. Understand user intent
    2. Find appropriate APIs
    3. Fetch documentation
    4. Generate integration code
    5. Respond to user questions

    The agent maintains conversation history and can handle multi-turn
    conversations with context awareness.

    Attributes:
        conversation_history: List of previous interactions
        tools: Registry of available tools
        max_iterations: Maximum ReAct loop iterations (prevents infinite loops)
        current_context: Current conversation context
    """

    def __init__(self, max_iterations: int = 10):
        """
        Initialize the API Integration Agent.

        Args:
            max_iterations: Maximum number of ReAct loop iterations
                          This prevents infinite loops while allowing
                          complex multi-step reasoning.

        Design notes:
        - We start with a simplified version (no LLM integration yet)
        - Step 8 will add Claude API for full reasoning
        - This version demonstrates the ReAct loop structure
        """
        self.conversation_history: List[Dict[str, Any]] = []
        self.max_iterations = max_iterations
        self.current_context: Dict[str, Any] = {}

        # Tool registry
        # Each tool is imported lazily to avoid circular dependencies
        self.tools = {
            'pattern_matcher': None,
            'doc_fetcher': None,
            'code_generator': None
        }

        logger.info(f"Agent initialized with max_iterations={max_iterations}")

    def _load_tools(self) -> None:
        """
        Lazy-load tools when needed.

        Why lazy loading?
        - Faster startup (don't import everything immediately)
        - Avoid circular import issues
        - Only load what's needed

        This method imports the actual tool modules when first used.
        """
        if self.tools['pattern_matcher'] is None:
            logger.debug("Loading tools...")

            # Add project root to path for imports
            import sys
            from pathlib import Path
            project_root = Path(__file__).parent.parent.parent
            if str(project_root) not in sys.path:
                sys.path.insert(0, str(project_root))

            # Import tools (these imports are inside the method to avoid circular deps)
            from src.tools.pattern_matcher import match_use_case_to_api
            from src.tools.doc_fetcher import fetch_api_docs
            from src.generators.python_generator import PythonCodeGenerator

            self.tools['pattern_matcher'] = match_use_case_to_api
            self.tools['doc_fetcher'] = fetch_api_docs
            self.tools['code_generator'] = PythonCodeGenerator()

            logger.debug("Tools loaded successfully")

    def _add_to_history(
        self,
        role: str,
        content: str,
        metadata: Optional[Dict] = None
    ) -> None:
        """
        Add an interaction to conversation history.

        Conversation history enables:
        - Context awareness (agent remembers previous exchanges)
        - Follow-up questions ("tell me more about that")
        - Debugging (trace what happened)

        Args:
            role: Who said this ("user", "agent", "tool")
            content: What was said
            metadata: Additional context (tool results, timestamps, etc.)

        Example:
            self._add_to_history(
                role="user",
                content="I want to send SMS",
                metadata={"timestamp": "2025-12-11T10:30:00"}
            )
        """
        entry = {
            'role': role,
            'content': content,
            'timestamp': datetime.now().isoformat(),
            'metadata': metadata or {}
        }

        self.conversation_history.append(entry)
        logger.debug(f"Added to history: {role} - {content[:50]}...")

    def _think(self, user_request: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Reasoning step: Decide what to do next.

        This is where the agent "thinks" about the situation and decides
        on the next action. In this simplified version, we use rule-based
        logic. In Step 8, Claude will do the reasoning.

        Args:
            user_request: What the user asked for
            context: Current context (previous tool results, etc.)

        Returns:
            Dictionary with:
                action: What tool to use ("pattern_matcher", "doc_fetcher", etc.)
                params: Parameters for the tool
                reasoning: Why this action was chosen

        Example:
            If user says "send SMS" and we haven't matched APIs yet:
            → action: "pattern_matcher", params: {query: "send SMS"}

            If we already matched Twilio but don't have docs:
            → action: "doc_fetcher", params: {api_name: "twilio"}
        """
        logger.info("Agent thinking...")

        # Check what we know so far
        has_api_match = 'matched_api' in context
        has_docs = 'api_docs' in context
        has_code = 'generated_code' in context

        # Decision tree (simplified reasoning)
        # Step 8 will replace this with Claude's reasoning

        if not has_api_match:
            # We don't know which API to use yet
            return {
                'action': 'pattern_matcher',
                'params': {'user_query': user_request},
                'reasoning': 'Need to identify which API matches the user request'
            }

        elif not has_docs:
            # We know the API but don't have documentation
            api_name = context['matched_api']['api_id']
            return {
                'action': 'doc_fetcher',
                'params': {'api_name': api_name},
                'reasoning': f'Need to fetch documentation for {api_name}'
            }

        elif not has_code:
            # We have API and docs, now generate code
            api_name = context['matched_api']['api_id']
            use_case = context.get('use_case', 'integration')
            return {
                'action': 'code_generator',
                'params': {
                    'api_name': api_name,
                    'use_case': use_case
                },
                'reasoning': f'Ready to generate integration code for {api_name}'
            }

        else:
            # We have everything - task complete!
            return {
                'action': 'FINISH',
                'params': {},
                'reasoning': 'All steps complete, ready to respond to user'
            }

    def _act(self, action: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Action step: Execute a tool.

        This is where the agent "acts" by calling the appropriate tool
        with the given parameters.

        Args:
            action: Which tool to use
            params: Parameters for the tool

        Returns:
            Tool result (structure depends on which tool)

        Raises:
            AgentError: If tool execution fails
        """
        logger.info(f"Agent acting: {action} with params {params}")

        # Ensure tools are loaded
        self._load_tools()

        try:
            if action == 'pattern_matcher':
                # Find matching APIs
                result = self.tools['pattern_matcher'](**params)
                return result

            elif action == 'doc_fetcher':
                # Fetch API documentation
                result = self.tools['doc_fetcher'](**params)
                return result

            elif action == 'code_generator':
                # Generate integration code
                result = self.tools['code_generator'].generate_integration_code(**params)
                return result

            elif action == 'FINISH':
                # No action needed, just finish
                return {'action': 'FINISH'}

            else:
                raise AgentError(f"Unknown action: {action}")

        except Exception as e:
            logger.error(f"Tool execution failed: {e}", exc_info=True)
            raise AgentError(f"Failed to execute {action}: {str(e)}")

    def _observe(self, action: str, result: Dict[str, Any]) -> str:
        """
        Observation step: Process and interpret tool results.

        This is where the agent "observes" what happened and extracts
        the key information from the tool result.

        Args:
            action: Which action was taken
            result: The result from the tool

        Returns:
            Human-readable observation string

        Example:
            Action: pattern_matcher
            Result: {matches: [{api_name: "Twilio", score: 0.95}]}
            Observation: "Found Twilio as best match with 95% confidence"
        """
        logger.info(f"Agent observing result from {action}")

        if action == 'pattern_matcher':
            if result.get('success') and result.get('matches'):
                top_match = result['matches'][0]
                return (f"Found {top_match['api_name']} as best match with "
                       f"{top_match['score']:.0%} confidence ({top_match['confidence']})")
            else:
                return "No suitable API found for this request"

        elif action == 'doc_fetcher':
            if result.get('success'):
                data = result['data']
                return (f"Retrieved documentation: {data['title']}, "
                       f"{len(data['sections'])} sections, "
                       f"{len(data['code_examples'])} code examples")
            else:
                return f"Failed to fetch documentation: {result.get('error')}"

        elif action == 'code_generator':
            if result.get('success'):
                return (f"Generated {len(result['code'])} characters of code "
                       f"({result['code'].count(chr(10))} lines)")
            else:
                return f"Failed to generate code: {result.get('error')}"

        elif action == 'FINISH':
            return "Task completed"

        else:
            return f"Completed action: {action}"

    def _update_context(
        self,
        action: str,
        result: Dict[str, Any],
        context: Dict[str, Any]
    ) -> None:
        """
        Update conversation context with new information.

        After each tool execution, we update the context with new information
        that subsequent steps can use.

        Args:
            action: Which action was taken
            result: The result from the tool
            context: Current context (modified in place)

        Side effects:
            Modifies the context dictionary in place
        """
        if action == 'pattern_matcher' and result.get('success'):
            if result.get('matches'):
                # Store the best matching API
                context['matched_api'] = result['matches'][0]
                context['all_matches'] = result['matches']

        elif action == 'doc_fetcher' and result.get('success'):
            # Store documentation
            context['api_docs'] = result['data']

        elif action == 'code_generator' and result.get('success'):
            # Store generated code
            context['generated_code'] = result['code']
            context['code_filename'] = result['filename']

    def _format_response(
        self,
        user_request: str,
        context: Dict[str, Any]
    ) -> str:
        """
        Format the final response to the user.

        This takes all the information gathered during the ReAct loop
        and formats it into a helpful, human-readable response.

        Args:
            user_request: Original user request
            context: All gathered context

        Returns:
            Formatted response string

        Example output:
            "I recommend using Twilio for SMS messaging.

            Here's production-ready Python code:

            ```python
            [... code ...]
            ```

            This code includes:
            - Environment variable configuration
            - Error handling with retries
            - Type hints and docstrings

            To use this code:
            1. Set TWILIO_ACCOUNT_SID and TWILIO_AUTH_TOKEN in .env
            2. Install dependencies: pip install twilio
            3. Run the code!

            Documentation: https://twilio.com/docs/api"
        """
        # Extract information from context
        matched_api = context.get('matched_api')
        generated_code = context.get('generated_code')
        api_docs = context.get('api_docs')

        # Build response
        response_parts = []

        # 1. Recommendation
        if matched_api:
            response_parts.append(
                f"I recommend using {matched_api['api_name']} for your use case.\n"
            )

            if matched_api.get('reason'):
                response_parts.append(
                    f"Why {matched_api['api_name']}? {matched_api['reason']}\n"
                )

        # 2. Generated code
        if generated_code:
            response_parts.append("\nHere's production-ready Python code:\n")
            response_parts.append("```python")
            response_parts.append(generated_code[:2000])  # Limit for readability
            if len(generated_code) > 2000:
                response_parts.append("\n... (code truncated, full version above) ...")
            response_parts.append("```\n")

            # Code features
            response_parts.append("\nThis code includes:")
            response_parts.append("- Environment variable configuration (secure)")
            response_parts.append("- Comprehensive error handling with retries")
            response_parts.append("- Type hints and docstrings")
            response_parts.append("- Input validation")
            response_parts.append("- Logging for debugging\n")

        # 3. Usage instructions
        if matched_api:
            response_parts.append("\nTo use this integration:")
            response_parts.append("1. Set up environment variables (see .env.example)")
            response_parts.append("2. Install dependencies: pip install -r requirements.txt")
            response_parts.append("3. Run the code!\n")

        # 4. Documentation link
        if api_docs:
            response_parts.append(
                f"\nOfficial documentation: {api_docs.get('url', 'N/A')}\n"
            )

        # If something went wrong
        if not matched_api and not generated_code:
            response_parts.append(
                "I couldn't find a suitable API for your request. "
                "Could you provide more details about what you're trying to accomplish?"
            )

        return '\n'.join(response_parts)

    def process_request(self, user_request: str) -> str:
        """
        Main entry point: Process a user request using the ReAct loop.

        This is the heart of the agent - the ReAct loop that:
        1. Thinks (decides what to do)
        2. Acts (uses a tool)
        3. Observes (processes result)
        4. Repeats until done

        Args:
            user_request: Natural language request from user

        Returns:
            Formatted response string

        Example:
            >>> agent = APIIntegrationAgent()
            >>> response = agent.process_request("I want to send SMS")
            >>> print(response)

        The ReAct Loop:
            Iteration 1: Think → Use pattern_matcher → Observe "Found Twilio"
            Iteration 2: Think → Use doc_fetcher → Observe "Got docs"
            Iteration 3: Think → Use code_generator → Observe "Generated code"
            Iteration 4: Think → FINISH → Return response
        """
        logger.info(f"Processing request: '{user_request}'")

        # Add user request to history
        self._add_to_history('user', user_request)

        # Initialize context for this request
        context = self.current_context.copy()
        context['original_request'] = user_request

        # ReAct Loop
        # This is the core agent loop that iterates until the task is complete
        for iteration in range(self.max_iterations):
            logger.info(f"ReAct iteration {iteration + 1}/{self.max_iterations}")

            # Step 1: THINK - Decide what to do next
            decision = self._think(user_request, context)

            logger.info(f"Thought: {decision['reasoning']}")
            self._add_to_history(
                'agent',
                f"Thought: {decision['reasoning']}",
                metadata={'iteration': iteration, 'decision': decision}
            )

            # Check if we're done
            if decision['action'] == 'FINISH':
                logger.info("Agent decided to finish")
                break

            # Step 2: ACT - Execute the tool
            try:
                result = self._act(decision['action'], decision['params'])

                self._add_to_history(
                    'tool',
                    f"Action: {decision['action']}",
                    metadata={'params': decision['params'], 'result': result}
                )

            except AgentError as e:
                logger.error(f"Action failed: {e}")
                self._add_to_history(
                    'agent',
                    f"Error: {str(e)}",
                    metadata={'iteration': iteration, 'error': str(e)}
                )
                return f"I encountered an error: {str(e)}"

            # Step 3: OBSERVE - Process the result
            observation = self._observe(decision['action'], result)

            logger.info(f"Observation: {observation}")
            self._add_to_history(
                'agent',
                f"Observation: {observation}",
                metadata={'iteration': iteration}
            )

            # Update context with new information
            self._update_context(decision['action'], result, context)

        # Check if we hit max iterations (safety check)
        if iteration >= self.max_iterations - 1:
            logger.warning("Reached maximum iterations")
            return "I reached the maximum number of steps. Please try rephrasing your request."

        # Format final response
        response = self._format_response(user_request, context)

        # Add response to history
        self._add_to_history('agent', response)

        # Update current context for potential follow-up questions
        self.current_context = context

        logger.info("Request processing complete")
        return response

    def get_conversation_history(self) -> List[Dict[str, Any]]:
        """
        Get the full conversation history.

        Useful for:
        - Debugging (what did the agent do?)
        - Analytics (how long did it take?)
        - Follow-up questions (what context do we have?)

        Returns:
            List of conversation entries

        Example:
            >>> history = agent.get_conversation_history()
            >>> for entry in history:
            >>>     print(f"{entry['role']}: {entry['content']}")
        """
        return self.conversation_history.copy()

    def clear_history(self) -> None:
        """
        Clear conversation history and context.

        Useful for:
        - Starting a fresh conversation
        - Resetting after an error
        - Testing

        Side effects:
            Clears conversation_history and current_context
        """
        logger.info("Clearing conversation history and context")
        self.conversation_history.clear()
        self.current_context.clear()


# ============================================================================
# Testing and Development Code
# ============================================================================

if __name__ == "__main__":
    """
    Test the agent with sample requests.

    This demonstrates:
    - How to create and use the agent
    - The ReAct loop in action
    - Conversation history tracking
    - Different types of requests
    """
    print("=" * 80)
    print("API Integration Agent - ReAct Loop Demo")
    print("=" * 80)
    print()

    # Create agent
    agent = APIIntegrationAgent(max_iterations=10)
    print("✅ Agent created successfully\n")

    # Test requests
    test_requests = [
        "I want to send SMS messages to users",
        "How do I accept credit card payments?",
        "I need to send email notifications",
    ]

    for i, request in enumerate(test_requests, 1):
        print(f"\n{'=' * 80}")
        print(f"Test {i}: {request}")
        print('=' * 80)

        try:
            response = agent.process_request(request)
            print(f"\n{response}\n")

            # Show conversation history summary
            history = agent.get_conversation_history()
            print(f"Conversation history: {len(history)} entries")

            # Clear for next test
            agent.clear_history()

        except Exception as e:
            print(f"❌ Error: {e}")

    print("\n" + "=" * 80)
    print("Demo complete!")
    print("=" * 80)
