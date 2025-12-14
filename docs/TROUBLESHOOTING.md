# Troubleshooting Guide

Common issues and their solutions.

## Table of Contents

- [Installation Issues](#installation-issues)
- [API Key Issues](#api-key-issues)
- [Import Errors](#import-errors)
- [Runtime Errors](#runtime-errors)
- [Performance Issues](#performance-issues)
- [CLI Issues](#cli-issues)
- [Testing Issues](#testing-issues)
- [General Debugging](#general-debugging)

---

## Installation Issues

### Issue: pip install fails

**Error:**
```
ERROR: Could not find a version that satisfies the requirement anthropic
```

**Possible Causes:**
- Python version too old
- Network issues
- PyPI outage

**Solution:**
```bash
# Check Python version (need 3.10+)
python --version

# Upgrade pip
pip install --upgrade pip

# Try again
pip install -r requirements.txt

# If still fails, install individually
pip install anthropic
pip install requests
pip install beautifulsoup4
# etc.
```

### Issue: Virtual environment not activating

**On macOS/Linux:**
```bash
# Make sure you're in project directory
cd /path/to/api_agent

# Create venv
python3 -m venv venv

# Activate
source venv/bin/activate

# You should see (venv) in prompt
```

**On Windows:**
```cmd
# Create venv
python -m venv venv

# Activate
venv\Scripts\activate.bat

# Or in PowerShell
venv\Scripts\Activate.ps1
```

---

## API Key Issues

### Issue: API key not found

**Error:**
```
ValueError: Anthropic API key required. Provide via api_key parameter or ANTHROPIC_API_KEY environment variable.
```

**Solution 1: Environment Variable**
```bash
export ANTHROPIC_API_KEY=sk-ant-xxxxxxxxxxxxx
```

**Solution 2: .env File**
```bash
# Create .env file
cp .env.example .env

# Edit and add your key
echo "ANTHROPIC_API_KEY=sk-ant-xxxxxxxxxxxxx" > .env
```

**Solution 3: Pass Directly**
```python
agent = ClaudeAPIAgent(api_key="sk-ant-xxxxxxxxxxxxx")
```

**Verify it's set:**
```bash
echo $ANTHROPIC_API_KEY
```

### Issue: Invalid API key

**Error:**
```
anthropic.AuthenticationError: Invalid API key
```

**Check:**
1. Key starts with `sk-ant-`
2. No extra spaces
3. Not a placeholder (`your-api-key-here`)
4. Key is valid (not revoked)

**Get a new key:**
1. Go to https://console.anthropic.com/
2. Navigate to API Keys
3. Create new key
4. Copy and set

### Issue: API key in placeholder format

**Error:**
```
InvalidInputError: ANTHROPIC_API_KEY appears to be a placeholder
```

**Solution:**
Replace placeholder with real key:
```bash
# Wrong
export ANTHROPIC_API_KEY=your-api-key-here

# Right
export ANTHROPIC_API_KEY=sk-ant-api03-abc123...
```

---

## Import Errors

### Issue: ModuleNotFoundError

**Error:**
```
ModuleNotFoundError: No module named 'src'
```

**Solution:**
Run from project root:
```bash
# Wrong - from subdirectory
cd src/agent
python claude_agent.py  # Won't work

# Right - from project root
cd /path/to/api_agent
python src/agent/claude_agent.py  # Works
```

**Or in scripts:**
```python
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

# Now imports work
from src.agent.claude_agent import ClaudeAPIAgent
```

### Issue: No module named 'anthropic'

**Error:**
```
ModuleNotFoundError: No module named 'anthropic'
```

**Solution:**
```bash
# Install dependencies
pip install -r requirements.txt

# Or install anthropic specifically
pip install anthropic

# Verify installation
python -c "import anthropic; print(anthropic.__version__)"
```

### Issue: No module named 'rich'

**Warning:**
```
⚠️  Rich library not available. Using plain text mode.
```

**Solution:**
```bash
pip install rich
```

**Note:** The CLI works without Rich (plain text mode), but you miss nice formatting.

---

## Runtime Errors

### Issue: Validation error - empty query

**Error:**
```
MissingRequiredFieldError: query is required
```

**Cause:**
Sent empty string to agent

**Solution:**
```python
# Wrong
response = agent.process_request("")

# Right
response = agent.process_request("I want to send SMS")
```

### Issue: Max iterations exceeded

**Error:**
```
MaxIterationsError: Agent reached maximum reasoning steps
```

**Cause:**
- Request too complex
- Agent stuck in loop
- Max iterations too low

**Solution:**
```python
# Increase max iterations
agent = ClaudeAPIAgent(max_iterations=20)

# Or break request into smaller parts
response1 = agent.process_request("I want to send SMS")
response2 = agent.process_request("How do I add error handling?")
```

### Issue: Rate limit exceeded

**Error:**
```
RateLimitError: API rate limit exceeded
```

**Solution:**
- Wait before retrying (agent auto-retries)
- Reduce request frequency
- Upgrade API plan if hitting limits often

**The agent automatically retries with exponential backoff**, but you can also:
```python
from src.utils.retry import retry_api_call

response = retry_api_call(
    lambda: agent.process_request(query),
    api_name="Claude"
)
```

### Issue: Network timeout

**Error:**
```
TimeoutError: Request timed out after 30 seconds
```

**Causes:**
- Slow internet connection
- Claude API slow
- Documentation fetch timeout

**Solution:**
- Check internet connection
- Try again (transient issue)
- Agent automatically retries

---

## Performance Issues

### Issue: First request very slow

**Behavior:**
First request takes 10-15 seconds, subsequent requests faster.

**This is normal:**
- Claude API initialization
- Model loading
- First tool execution

**Not a bug** - expected behavior.

### Issue: All requests slow

**If every request takes >30 seconds:**

**Check:**
1. Internet connection speed
2. Claude API status (console.anthropic.com)
3. Your location (latency to API servers)

**Optimize:**
```python
# Reduce max_tokens for faster responses
agent = ClaudeAPIAgent(max_tokens=2048)  # Instead of 4096

# Clear history to reduce context
agent.clear_history()
```

### Issue: Memory usage high

**If using a lot of RAM:**

**Cause:**
Long conversation history

**Solution:**
```python
# Clear history periodically
agent.clear_history()

# Or check history size
history = agent.get_conversation_history()
if len(history) > 100:
    agent.clear_history()
```

---

## CLI Issues

### Issue: CLI doesn't start

**Error:**
```
Command not found: python
```

**Solution:**
```bash
# Use python3
python3 agent.py

# Or activate venv first
source venv/bin/activate
python agent.py
```

### Issue: Rich formatting not working

**See:**
Plain text instead of colored panels

**Causes:**
1. Rich not installed
2. Terminal doesn't support colors
3. Running in non-interactive mode (pipe/redirect)

**Solution:**
```bash
# Install Rich
pip install rich

# Use modern terminal
# - macOS: iTerm2 or default Terminal.app
# - Windows: Windows Terminal
# - Linux: GNOME Terminal, Konsole, etc.

# Check terminal support
echo $TERM  # Should show xterm-256color or similar
```

### Issue: Ctrl+C doesn't work

**Behavior:**
Ctrl+C doesn't interrupt

**Solution:**
- Press Ctrl+C twice (force exit)
- Or use `/exit` command
- Or close terminal

### Issue: Command history not working

**Using up/down arrows doesn't recall commands:**

**This is expected** - basic input() doesn't support history.

**Workaround:**
Use interactive Python shell:
```python
python -i agent.py
```

Or use a better input library (future enhancement).

---

## Testing Issues

### Issue: Tests fail with API key error

**When running tests:**
```
ValueError: Anthropic API key required
```

**Cause:**
Tests try to create agent but no API key set

**Solution:**
Most tests use mocks and don't need real API key:
```bash
# Set dummy key for tests
export ANTHROPIC_API_KEY=sk-ant-test-key-12345

# Run tests
python run_tests.py
```

### Issue: Tests fail with import errors

**Error:**
```
ModuleNotFoundError: No module named 'pytest'
```

**Solution:**
```bash
pip install pytest pytest-cov
```

### Issue: All tests skipped

**Output:**
```
===== 0 passed, 50 skipped in 0.5s =====
```

**Cause:**
Using pytest markers to skip tests

**Solution:**
```bash
# Run all tests including slow ones
pytest tests/ -v

# Check which tests are being skipped
pytest tests/ -v -rs
```

---

## General Debugging

### Enable Debug Logging

```python
import logging

# Set to DEBUG for detailed output
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

# Now run your code
agent = ClaudeAPIAgent()
response = agent.process_request("...")
```

### Check What's Being Sent to Claude

```python
agent = ClaudeAPIAgent()

# Before processing
print("System prompt:", agent.system_prompt[:200])
print("Tools:", [t['name'] for t in agent.tool_descriptions])

# After processing
response = agent.process_request("...")

# Check messages
print("Messages sent:")
for msg in agent.current_messages:
    print(f"  {msg['role']}: {str(msg['content'])[:100]}...")
```

### Inspect Conversation History

```python
history = agent.get_conversation_history()

print(f"History has {len(history)} entries")

for entry in history:
    print(f"\nRole: {entry['role']}")
    print(f"Time: {entry['timestamp']}")
    print(f"Content: {entry['content'][:100]}...")
    print(f"Metadata: {entry.get('metadata', {})}")
```

### Test Tools Independently

```python
# Test pattern matcher
from src.tools.pattern_matcher import match_use_case_to_api

result = match_use_case_to_api("send SMS")
print(result)

# Test code generator
from src.generators.python_generator import PythonCodeGenerator

generator = PythonCodeGenerator()
result = generator.generate_integration_code("Twilio", "send SMS")
print(result)
```

### Validate Your Environment

```python
import sys
import os

print("Python version:", sys.version)
print("Python path:", sys.executable)
print("Project root:", os.getcwd())
print("API key set:", "ANTHROPIC_API_KEY" in os.environ)

# Check imports
try:
    import anthropic
    print("✅ anthropic:", anthropic.__version__)
except ImportError:
    print("❌ anthropic not installed")

try:
    import rich
    print("✅ rich:", rich.__version__)
except ImportError:
    print("❌ rich not installed")

# etc.
```

---

## Common Error Messages

### "API key appears to be a placeholder"

**Fix:** Use your real API key, not `your-api-key-here`

### "Query cannot be empty"

**Fix:** Provide a non-empty query string

### "Could not match user query to any API"

**Fix:** Be more specific about what you want to do

**Examples:**
```
❌ "Help me with API"
✅ "I want to send SMS messages"

❌ "Integration"
✅ "I need to accept credit card payments with Stripe"
```

### "Failed to fetch documentation"

**Causes:**
- No internet connection
- Documentation website down
- Network timeout

**Fix:**
- Check internet
- Try again later
- Agent will use fallback if available

### "Module 'src' has no attribute 'agent'"

**Fix:** Import correctly:
```python
# Wrong
import src
agent = src.agent.ClaudeAPIAgent()

# Right
from src.agent.claude_agent import ClaudeAPIAgent
agent = ClaudeAPIAgent()
```

---

## Still Having Issues?

1. **Check error message** - Most include helpful suggestions
2. **Enable debug logging** - See what's happening
3. **Run examples** - Compare with working code
4. **Read the docs** - Check GETTING_STARTED.md, USAGE_GUIDE.md
5. **Check tests** - See how tests use the code
6. **Search issues** - Someone may have had the same problem
7. **Create minimal reproduction** - Isolate the problem

## Minimal Reproduction Example

If reporting an issue, provide:

```python
#!/usr/bin/env python3
"""
Minimal reproduction of issue.
"""
import os
from src.agent.claude_agent import ClaudeAPIAgent

# Set API key
os.environ['ANTHROPIC_API_KEY'] = 'sk-ant-test-key'

# Create agent
agent = ClaudeAPIAgent()

# The problematic code
try:
    response = agent.process_request("test query")
    print("Success:", response)
except Exception as e:
    print("Error:", e)
    import traceback
    traceback.print_exc()
```

Include:
- Python version
- OS
- Full error message
- What you expected
- What actually happened

---

## Quick Reference

**Check API key:**
```bash
echo $ANTHROPIC_API_KEY
```

**Reinstall dependencies:**
```bash
pip install --force-reinstall -r requirements.txt
```

**Clear Python cache:**
```bash
find . -type d -name __pycache__ -exec rm -r {} +
find . -type f -name '*.pyc' -delete
```

**Test imports:**
```bash
python -c "from src.agent.claude_agent import ClaudeAPIAgent; print('OK')"
```

**Run with debug:**
```bash
PYTHONDONTWRITEBYTECODE=1 python -v agent.py
```

---

**Most issues are:**
1. Missing/invalid API key (60%)
2. Import errors (running from wrong directory) (20%)
3. Missing dependencies (10%)
4. Other (10%)

**Check those first!**
