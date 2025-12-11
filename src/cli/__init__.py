"""
CLI Package for API Integration Agent

This package provides the command-line interface for interacting with the agent.

Main Components:
- cli.py: Interactive REPL-based CLI with Rich formatting
- InteractiveCLI: Main CLI class

Usage:
    from src.cli import InteractiveCLI

    cli = InteractiveCLI()
    cli.run()

Or run directly:
    python -m src.cli.cli
    python src/cli/cli.py
"""

from .cli import InteractiveCLI

__all__ = ['InteractiveCLI']
