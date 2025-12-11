#!/usr/bin/env python3
"""
Convenience launcher for API Integration Agent CLI.

This script provides an easy way to run the agent from the project root:

    python agent.py

Instead of:

    python src/cli/cli.py

It's a simple wrapper that imports and runs the interactive CLI.
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

# Import and run CLI
from src.cli.cli import main

if __name__ == "__main__":
    main()
