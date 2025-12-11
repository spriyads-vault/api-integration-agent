"""
Python Code Generator

This module generates production-ready Python code for API integrations using Jinja2 templates.
It combines:
- Structured templates (consistent code patterns)
- API registry data (authentication, endpoints, etc.)
- User requirements (use case, parameters)

The generator creates code that follows best practices:
- Environment variable configuration
- Comprehensive error handling
- Type hints and docstrings
- Logging for debugging
- Retry logic for resilience

Architecture:
- Templates define code structure (templates/)
- Registry provides API metadata (knowledge/api_registry.json)
- This module orchestrates rendering with proper data

Example:
    >>> result = generate_integration_code("stripe", "payment_processing")
    >>> print(result['code'])  # Working Python code!
"""

import json
import logging
from pathlib import Path
from typing import Dict, List, Optional, Any

from jinja2 import Environment, FileSystemLoader, TemplateNotFound

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class CodeGeneratorError(Exception):
    """
    Custom exception for code generation errors.

    Separating generation errors from other errors allows better
    error handling and user feedback.
    """
    pass


class PythonCodeGenerator:
    """
    Generator for Python API integration code.

    This class:
    1. Loads templates from the templates/ directory
    2. Loads API metadata from the knowledge base
    3. Combines them to generate working code
    4. Handles different authentication types and patterns

    Attributes:
        template_env: Jinja2 environment for loading templates
        api_registry: Loaded API registry data
        patterns: Loaded integration patterns data
    """

    def __init__(self):
        """
        Initialize the code generator.

        Sets up Jinja2 environment and loads knowledge base files.
        """
        # Set up Jinja2 template environment
        # FileSystemLoader finds templates in the templates/ directory
        template_dir = Path(__file__).parent.parent.parent / "templates"
        self.template_env = Environment(
            loader=FileSystemLoader(str(template_dir)),
            # trim_blocks removes newlines after template tags
            # lstrip_blocks removes leading whitespace before template tags
            # This makes templates more readable without affecting output
            trim_blocks=True,
            lstrip_blocks=True,
        )

        logger.debug(f"Initialized Jinja2 with template dir: {template_dir}")

        # Load knowledge base files
        self.api_registry = self._load_api_registry()
        self.patterns = self._load_patterns()

        logger.info(f"Code generator initialized with {len(self.api_registry['apis'])} APIs")

    def _load_api_registry(self) -> Dict:
        """
        Load the API registry from the knowledge base.

        Returns:
            Dict: Complete API registry

        Raises:
            CodeGeneratorError: If registry file is missing or invalid
        """
        registry_path = Path(__file__).parent.parent.parent / "knowledge" / "api_registry.json"

        try:
            with open(registry_path, 'r') as f:
                registry = json.load(f)
            logger.debug("API registry loaded successfully")
            return registry
        except FileNotFoundError:
            raise CodeGeneratorError(f"API registry not found at {registry_path}")
        except json.JSONDecodeError as e:
            raise CodeGeneratorError(f"Invalid JSON in API registry: {e}")

    def _load_patterns(self) -> Dict:
        """
        Load integration patterns from the knowledge base.

        Returns:
            Dict: Integration patterns and best practices

        Raises:
            CodeGeneratorError: If patterns file is missing or invalid
        """
        patterns_path = Path(__file__).parent.parent.parent / "knowledge" / "patterns.json"

        try:
            with open(patterns_path, 'r') as f:
                patterns = json.load(f)
            logger.debug("Integration patterns loaded successfully")
            return patterns
        except FileNotFoundError:
            raise CodeGeneratorError(f"Patterns file not found at {patterns_path}")
        except json.JSONDecodeError as e:
            raise CodeGeneratorError(f"Invalid JSON in patterns file: {e}")

    def _get_api_by_name(self, api_name: str) -> Optional[Dict]:
        """
        Find an API in the registry by name or ID.

        Args:
            api_name: Name or ID of the API (case-insensitive)

        Returns:
            API dictionary if found, None otherwise
        """
        api_name_lower = api_name.lower()

        for api in self.api_registry['apis']:
            if api['id'].lower() == api_name_lower or api['name'].lower() == api_name_lower:
                return api

        return None

    def _prepare_template_context(
        self,
        api: Dict,
        use_case: str,
        function_name: Optional[str] = None,
        additional_params: Optional[Dict] = None
    ) -> Dict[str, Any]:
        """
        Prepare the context (variables) for template rendering.

        This is where we transform API registry data into template variables.

        Args:
            api: API dictionary from registry
            use_case: What the integration will do (e.g., "send_sms", "payment")
            function_name: Name for the generated function
            additional_params: Extra parameters for customization

        Returns:
            Dictionary of template variables
        """
        additional_params = additional_params or {}

        # Extract API information
        api_name = api['name']
        api_id = api['id']

        # Get SDK information
        sdk_info = api.get('sdk', {}).get('python', {})
        sdk_package = sdk_info.get('package', api_id)
        sdk_import = sdk_info.get('import', f"import {sdk_package}")

        # Get authentication information
        auth = api['auth']
        auth_type = auth['type']

        # Determine environment variables needed
        env_vars = []
        env_var_descriptions = {}

        if auth_type == 'api_key':
            env_var = auth['env_var']
            env_vars.append(env_var)
            env_var_descriptions[env_var] = auth.get('description', 'API key for authentication')

        elif auth_type == 'basic_auth':
            username_var = auth['username_env_var']
            password_var = auth['password_env_var']
            env_vars.extend([username_var, password_var])
            env_var_descriptions[username_var] = "Account SID for authentication"
            env_var_descriptions[password_var] = "Auth token for authentication"

        elif auth_type in ['bearer_token', 'token']:
            env_var = auth['env_var']
            env_vars.append(env_var)
            env_var_descriptions[env_var] = auth.get('description', 'Bearer token for authentication')

        # Generate function name if not provided
        if not function_name:
            # Convert use case to function name: "send_sms" -> "send_sms"
            function_name = use_case.replace(' ', '_').lower()
            if not function_name.startswith(api_id):
                function_name = f"{api_id}_{function_name}"

        # Prepare client initialization code based on auth type
        client_initialization = self._generate_client_init(api, auth)

        # Get API-specific exception class
        api_exception = self._get_api_exception(api)

        # Prepare function parameters
        function_params = self._generate_function_params(api, use_case, additional_params)

        # Prepare API call code
        api_call = self._generate_api_call(api, use_case, function_params)

        # Prepare response formatting
        response_formatting = "response"  # Default, can be customized

        # Build template context
        context = {
            'api_name': api_name,
            'api_id': api_id,
            'sdk_package': sdk_package,
            'sdk_import': sdk_import,
            'env_vars': env_vars,
            'env_var_descriptions': env_var_descriptions,
            'function_name': function_name,
            'function_description': self._generate_function_description(api, use_case),
            'function_params': function_params,
            'client_initialization': client_initialization,
            'api_call': api_call,
            'api_exception': api_exception,
            'response_formatting': response_formatting,
            'example_params': self._generate_example_params(function_params),
            'needs_requests': auth_type in ['api_key', 'bearer_token'],  # Some SDKs handle this
            'filename': f"{api_id}_{use_case}.py",
        }

        # Merge any additional parameters
        context.update(additional_params)

        return context

    def _generate_client_init(self, api: Dict, auth: Dict) -> str:
        """
        Generate client initialization code based on authentication type.

        Different APIs use different authentication patterns.
        This generates the appropriate initialization code.

        Args:
            api: API dictionary
            auth: Authentication dictionary

        Returns:
            Python code string for client initialization
        """
        auth_type = auth['type']
        api_id = api['id']

        if api_id == 'stripe':
            # Stripe uses module-level API key configuration
            return f"import stripe\n        stripe.api_key = config.{auth['env_var']}"

        elif api_id == 'twilio':
            # Twilio uses Client class with SID and token
            username_var = auth['username_env_var']
            password_var = auth['password_env_var']
            return f"client = Client(config.{username_var}, config.{password_var})"

        elif api_id == 'sendgrid':
            # SendGrid uses API client with API key
            return f"client = SendGridAPIClient(config.{auth['env_var']})"

        elif api_id == 'slack':
            # Slack uses WebClient with bot token
            return f"client = WebClient(token=config.{auth['env_var']})"

        elif api_id == 'github':
            # GitHub uses Github class with token
            return f"client = Github(config.{auth['env_var']})"

        else:
            # Generic initialization
            return f"# Initialize {api['name']} client\n        # client = {api['name']}Client(api_key=config.{auth['env_var']})"

    def _get_api_exception(self, api: Dict) -> str:
        """
        Get the exception class name for API-specific errors.

        Args:
            api: API dictionary

        Returns:
            Exception class name
        """
        api_id = api['id']

        # Map API IDs to their exception classes
        exception_map = {
            'stripe': 'stripe.error.StripeError',
            'twilio': 'Exception',  # Twilio uses generic exceptions
            'sendgrid': 'Exception',
            'slack': 'slack_sdk.errors.SlackApiError',
            'github': 'github.GithubException',
        }

        return exception_map.get(api_id, 'Exception')

    def _generate_function_params(
        self,
        api: Dict,
        use_case: str,
        additional_params: Dict
    ) -> List[Dict]:
        """
        Generate function parameters based on use case.

        This creates the parameter list for the generated function.

        Args:
            api: API dictionary
            use_case: What the integration will do
            additional_params: Additional customization

        Returns:
            List of parameter dictionaries
        """
        # Default parameters that most use cases need
        params = []

        # Use case-specific parameters
        if 'sms' in use_case.lower() or 'message' in use_case.lower():
            params = [
                {
                    'name': 'to_phone',
                    'type': 'str',
                    'description': 'Recipient phone number in E.164 format (e.g., +1234567890)',
                    'optional': False,
                    'validation': 'not to_phone or not to_phone.startswith("+")',
                    'validation_error': 'Phone number must be in E.164 format (start with +)',
                },
                {
                    'name': 'message',
                    'type': 'str',
                    'description': 'Message content to send',
                    'optional': False,
                    'validation': 'not message',
                    'validation_error': 'Message cannot be empty',
                },
                {
                    'name': 'from_phone',
                    'type': 'Optional[str]',
                    'description': 'Sender phone number (Twilio number)',
                    'optional': True,
                    'default': 'None',
                },
            ]

        elif 'email' in use_case.lower():
            params = [
                {
                    'name': 'to_email',
                    'type': 'str',
                    'description': 'Recipient email address',
                    'optional': False,
                    'validation': 'not to_email or "@" not in to_email',
                    'validation_error': 'Invalid email address',
                },
                {
                    'name': 'subject',
                    'type': 'str',
                    'description': 'Email subject line',
                    'optional': False,
                },
                {
                    'name': 'content',
                    'type': 'str',
                    'description': 'Email body content',
                    'optional': False,
                },
                {
                    'name': 'from_email',
                    'type': 'Optional[str]',
                    'description': 'Sender email address',
                    'optional': True,
                    'default': 'None',
                },
            ]

        elif 'payment' in use_case.lower():
            params = [
                {
                    'name': 'amount',
                    'type': 'int',
                    'description': 'Payment amount in cents (e.g., 1000 for $10.00)',
                    'optional': False,
                    'validation': 'amount <= 0',
                    'validation_error': 'Amount must be positive',
                },
                {
                    'name': 'currency',
                    'type': 'str',
                    'description': 'Currency code (e.g., "usd", "eur")',
                    'optional': False,
                    'default': '"usd"',
                },
            ]

        elif 'slack' in api['id'].lower() or 'notification' in use_case.lower():
            params = [
                {
                    'name': 'channel',
                    'type': 'str',
                    'description': 'Slack channel ID or name (e.g., "#general")',
                    'optional': False,
                },
                {
                    'name': 'message',
                    'type': 'str',
                    'description': 'Message content to send',
                    'optional': False,
                },
            ]

        elif 'github' in api['id'].lower() or 'issue' in use_case.lower():
            params = [
                {
                    'name': 'repo',
                    'type': 'str',
                    'description': 'Repository name in format "owner/repo"',
                    'optional': False,
                    'validation': '"/" not in repo',
                    'validation_error': 'Repository must be in format "owner/repo"',
                },
                {
                    'name': 'title',
                    'type': 'str',
                    'description': 'Issue title',
                    'optional': False,
                },
                {
                    'name': 'body',
                    'type': 'Optional[str]',
                    'description': 'Issue description',
                    'optional': True,
                    'default': 'None',
                },
            ]

        else:
            # Generic parameters for unknown use cases
            params = [
                {
                    'name': 'data',
                    'type': 'Dict[str, Any]',
                    'description': 'Request data',
                    'optional': False,
                },
            ]

        return params

    def _generate_api_call(
        self,
        api: Dict,
        use_case: str,
        function_params: List[Dict]
    ) -> str:
        """
        Generate the actual API call code.

        This creates the code that calls the API with appropriate parameters.

        Args:
            api: API dictionary
            use_case: What the integration will do
            function_params: Function parameters

        Returns:
            Python code string for the API call
        """
        api_id = api['id']

        # Generate API-specific call code
        if api_id == 'stripe' and 'payment' in use_case.lower():
            return """response = stripe.PaymentIntent.create(
            amount=amount,
            currency=currency,
            automatic_payment_methods={'enabled': True},
        )"""

        elif api_id == 'twilio' and 'sms' in use_case.lower():
            return """response = client.messages.create(
            to=to_phone,
            from_=from_phone or os.getenv('TWILIO_PHONE_NUMBER'),
            body=message
        )"""

        elif api_id == 'sendgrid' and 'email' in use_case.lower():
            return """from sendgrid.helpers.mail import Mail
        message = Mail(
            from_email=from_email or os.getenv('SENDGRID_FROM_EMAIL'),
            to_emails=to_email,
            subject=subject,
            plain_text_content=content
        )
        response = client.send(message)"""

        elif api_id == 'slack':
            return """response = client.chat_postMessage(
            channel=channel,
            text=message
        )"""

        elif api_id == 'github' and 'issue' in use_case.lower():
            return """repo_obj = client.get_repo(repo)
        response = repo_obj.create_issue(
            title=title,
            body=body or ''
        )"""

        else:
            # Generic API call
            return "# API call placeholder\n        response = client.request(data)"

    def _generate_function_description(self, api: Dict, use_case: str) -> str:
        """
        Generate a descriptive docstring for the function.

        Args:
            api: API dictionary
            use_case: What the integration will do

        Returns:
            Function description string
        """
        api_name = api['name']
        use_case_readable = use_case.replace('_', ' ').title()

        return f"{use_case_readable} using {api_name} API."

    def _generate_example_params(self, function_params: List[Dict]) -> str:
        """
        Generate example parameter values for documentation.

        Args:
            function_params: List of function parameters

        Returns:
            String showing example parameter values
        """
        examples = []
        for param in function_params:
            if not param.get('optional', False):
                if param['type'] == 'str':
                    examples.append(f'{param["name"]}="example_value"')
                elif param['type'] == 'int':
                    examples.append(f'{param["name"]}=1000')
                elif 'Dict' in param['type']:
                    examples.append(f'{param["name"]}={{}}')
                else:
                    examples.append(f'{param["name"]}=...')

        return ', '.join(examples)

    def generate_integration_code(
        self,
        api_name: str,
        use_case: str,
        function_name: Optional[str] = None,
        template_name: str = "base_api_template.py.jinja2",
        **kwargs
    ) -> Dict[str, Any]:
        """
        Generate Python code for an API integration.

        This is the main entry point for code generation.

        Args:
            api_name: Name of the API (e.g., "stripe", "twilio")
            use_case: What to accomplish (e.g., "send_sms", "payment")
            function_name: Optional custom function name
            template_name: Template file to use
            **kwargs: Additional parameters for customization

        Returns:
            Dictionary containing:
                success (bool): Whether generation succeeded
                code (str): Generated Python code
                filename (str): Suggested filename
                api_name (str): API name
                error (str): Error message if failed

        Example:
            >>> generator = PythonCodeGenerator()
            >>> result = generator.generate_integration_code("twilio", "send_sms")
            >>> if result['success']:
            >>>     with open(result['filename'], 'w') as f:
            >>>         f.write(result['code'])
        """
        logger.info(f"Generating code for {api_name} - {use_case}")

        try:
            # Step 1: Find API in registry
            api = self._get_api_by_name(api_name)
            if not api:
                error_msg = f"API '{api_name}' not found in registry"
                logger.error(error_msg)
                return {
                    'success': False,
                    'error': error_msg,
                    'code': None,
                    'filename': None,
                    'api_name': api_name
                }

            # Step 2: Prepare template context
            context = self._prepare_template_context(
                api=api,
                use_case=use_case,
                function_name=function_name,
                additional_params=kwargs
            )

            # Step 3: Load template
            try:
                template = self.template_env.get_template(template_name)
            except TemplateNotFound:
                error_msg = f"Template '{template_name}' not found"
                logger.error(error_msg)
                return {
                    'success': False,
                    'error': error_msg,
                    'code': None,
                    'filename': None,
                    'api_name': api_name
                }

            # Step 4: Render template with context
            generated_code = template.render(**context)

            logger.info(f"Successfully generated {len(generated_code)} characters of code")

            return {
                'success': True,
                'code': generated_code,
                'filename': context['filename'],
                'api_name': api['name'],
                'error': None
            }

        except Exception as e:
            error_msg = f"Code generation failed: {str(e)}"
            logger.error(error_msg, exc_info=True)
            return {
                'success': False,
                'error': error_msg,
                'code': None,
                'filename': None,
                'api_name': api_name
            }


# ============================================================================
# Testing and Development Code
# ============================================================================

if __name__ == "__main__":
    """
    Test the code generator with sample API integrations.

    This demonstrates:
    - How to use the PythonCodeGenerator class
    - What generated code looks like
    - Different use cases for different APIs
    """
    print("=" * 80)
    print("Python Code Generator - Test Suite")
    print("=" * 80)
    print()

    # Initialize generator
    try:
        generator = PythonCodeGenerator()
        print("✅ Code generator initialized successfully")
        print()
    except Exception as e:
        print(f"❌ Failed to initialize generator: {e}")
        exit(1)

    # Test cases: (api_name, use_case)
    test_cases = [
        ("stripe", "payment_processing"),
        ("twilio", "send_sms"),
        ("sendgrid", "send_email"),
        ("slack", "send_notification"),
        ("github", "create_issue"),
    ]

    for api_name, use_case in test_cases:
        print(f"📝 Generating: {api_name} - {use_case}")
        print("-" * 80)

        result = generator.generate_integration_code(api_name, use_case)

        if result['success']:
            print(f"✅ Success!")
            print(f"   Filename: {result['filename']}")
            print(f"   Code length: {len(result['code'])} characters")
            print(f"   Lines: {result['code'].count(chr(10))} lines")
            print()
            print("   Preview (first 500 characters):")
            print("   " + "-" * 76)
            print("   " + result['code'][:500].replace("\n", "\n   "))
            print("   ...")
        else:
            print(f"❌ Failed: {result['error']}")

        print()

    print("=" * 80)
    print("Test complete! Generated code can be customized using template parameters.")
    print("=" * 80)
