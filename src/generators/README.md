# Code Generators

This directory contains code generation modules that create integration code for various APIs.

## What is Code Generation?

Code generation is the process of programmatically creating source code. Instead of manually writing repetitive integration code, we use templates and data to generate it automatically.

## Architecture

```
Template (structure) + API Data (specifics) = Generated Code
      ↓                      ↓                       ↓
  Jinja2 file          api_registry.json        Working Python
```

## Available Generators

### `python_generator.py` - Python Code Generator

**Purpose**: Generate production-ready Python code for API integrations

**Main Class**: `PythonCodeGenerator`

**Usage**:
```python
from src.generators.python_generator import PythonCodeGenerator

generator = PythonCodeGenerator()
result = generator.generate_integration_code("stripe", "payment_processing")

if result['success']:
    with open(result['filename'], 'w') as f:
        f.write(result['code'])
```

**Features**:
- Environment variable configuration
- Comprehensive error handling with retries
- Type hints and docstrings
- Logging for debugging
- Input validation
- Production-ready patterns

**Supported Use Cases**:
- `send_sms` - SMS messaging (Twilio)
- `send_email` - Email delivery (SendGrid)
- `payment_processing` - Payment intents (Stripe)
- `send_notification` - Slack messages (Slack)
- `create_issue` - GitHub issues (GitHub)

## Templates

Templates are stored in the `templates/` directory at the project root.

### `base_api_template.py.jinja2`

The main template for Python API integrations. Includes:

- **Configuration Class**: Loads credentials from env vars
- **Error Handling**: Custom exceptions and retry logic
- **Main Function**: Orchestrates the API call
- **Utility Functions**: Credential validation
- **Example Usage**: Shows how to use the generated code

**Template Variables**:
- `api_name`: Name of the API (e.g., "Stripe")
- `function_name`: Name of the generated function
- `env_vars`: List of required environment variables
- `client_initialization`: Code to initialize API client
- `api_call`: Code to make the API request
- `function_params`: List of function parameters

## How Code Generation Works

### Step 1: Load API Metadata

```python
api = {
    "id": "stripe",
    "name": "Stripe",
    "auth": {
        "type": "api_key",
        "env_var": "STRIPE_API_KEY"
    },
    "sdk": {
        "python": {
            "package": "stripe",
            "import": "import stripe"
        }
    }
}
```

### Step 2: Prepare Template Context

```python
context = {
    "api_name": "Stripe",
    "function_name": "create_payment_intent",
    "env_vars": ["STRIPE_API_KEY"],
    "client_initialization": "stripe.api_key = config.STRIPE_API_KEY",
    "api_call": "stripe.PaymentIntent.create(...)"
}
```

### Step 3: Render Template

```python
template = env.get_template("base_api_template.py.jinja2")
code = template.render(**context)
```

### Step 4: Return Generated Code

```python
return {
    "success": True,
    "code": code,
    "filename": "stripe_payment_processing.py"
}
```

## Why Template-Based Generation?

### Alternative 1: String Concatenation ❌
```python
code = "import " + sdk_name + "\n"
code += "def " + function_name + "()"
# Hard to read, error-prone, no syntax highlighting
```

### Alternative 2: LLM-Only Generation ❌
```python
prompt = "Generate Stripe payment code"
code = llm.generate(prompt)
# Inconsistent, may hallucinate, expensive
```

### Our Approach: Templates + LLM ✅
```python
# Template provides structure (consistent, tested)
# LLM provides use-case specific logic (flexible)
# Best of both worlds!
```

## Benefits

1. **Consistency**: Every generated file follows the same structure
2. **Quality**: Templates encode best practices
3. **Speed**: Generate code in milliseconds
4. **Testability**: Templates can be tested separately
5. **Maintainability**: Update template → all generated code improves
6. **Education**: Generated code teaches best practices

## Extending the Generator

### Adding a New Use Case

1. Add parameter mapping in `_generate_function_params()`
2. Add API call code in `_generate_api_call()`
3. Test with example API

### Adding a New Template

1. Create `.jinja2` file in `templates/`
2. Use existing variables or add new ones to context
3. Specify template name when calling `generate_integration_code()`

### Adding a New Language

1. Create new generator (e.g., `javascript_generator.py`)
2. Create language-specific templates
3. Follow same pattern as `PythonCodeGenerator`

## Testing

See `tests/test_code_generator_unit.py` for unit tests.

Full integration tests (with actual code generation) coming in Step 10.
