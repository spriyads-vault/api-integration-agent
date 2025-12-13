#!/usr/bin/env python3
"""
Test Runner Script

Convenience script to run different test suites.

Usage:
    python run_tests.py                    # Run all tests
    python run_tests.py --unit             # Run unit tests only
    python run_tests.py --integration      # Run integration tests only
    python run_tests.py --fast             # Skip slow tests
    python run_tests.py --coverage         # Run with coverage report
    python run_tests.py --verbose          # Verbose output

Examples:
    python run_tests.py --integration --fast
    python run_tests.py --coverage --verbose
"""

import sys
import subprocess
import argparse
from pathlib import Path


def run_tests(args):
    """
    Run pytest with the specified arguments.

    Args:
        args: Parsed command-line arguments
    """
    # Build pytest command
    cmd = ["pytest"]

    # Add test paths
    if args.unit:
        cmd.append("tests/test_*.py")  # Unit test files at root
    elif args.integration:
        cmd.append("tests/integration/")
    else:
        cmd.append("tests/")  # All tests

    # Add pytest flags
    if args.verbose:
        cmd.append("-v")
    else:
        cmd.append("-q")  # Quiet mode by default

    # Skip slow tests
    if args.fast:
        cmd.extend(["-m", "not slow"])

    # Coverage
    if args.coverage:
        cmd.extend([
            "--cov=src",
            "--cov-report=html",
            "--cov-report=term"
        ])

    # Show output
    if args.show_output:
        cmd.append("-s")

    # Fail fast (stop on first failure)
    if args.fail_fast:
        cmd.append("-x")

    # Print command
    print("=" * 70)
    print("Running tests:")
    print(" ".join(cmd))
    print("=" * 70)
    print()

    # Run pytest
    result = subprocess.run(cmd)

    # Print summary
    print()
    print("=" * 70)
    if result.returncode == 0:
        print("✅ All tests passed!")
    else:
        print(f"❌ Tests failed (exit code: {result.returncode})")

    if args.coverage:
        print()
        print("Coverage report generated:")
        print("  Open: htmlcov/index.html")

    print("=" * 70)

    return result.returncode


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Run test suite for API Integration Agent",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s                         # Run all tests
  %(prog)s --unit                  # Unit tests only
  %(prog)s --integration           # Integration tests only
  %(prog)s --fast                  # Skip slow tests
  %(prog)s --coverage              # With coverage
  %(prog)s --verbose --fail-fast   # Verbose, stop on first failure
        """
    )

    # Test selection
    test_group = parser.add_mutually_exclusive_group()
    test_group.add_argument(
        '--unit',
        action='store_true',
        help='Run unit tests only'
    )
    test_group.add_argument(
        '--integration',
        action='store_true',
        help='Run integration tests only'
    )

    # Test options
    parser.add_argument(
        '--fast',
        action='store_true',
        help='Skip slow tests (marked with @pytest.mark.slow)'
    )
    parser.add_argument(
        '--coverage',
        action='store_true',
        help='Generate coverage report'
    )
    parser.add_argument(
        '-v', '--verbose',
        action='store_true',
        help='Verbose output'
    )
    parser.add_argument(
        '-s', '--show-output',
        action='store_true',
        help='Show print statements and output'
    )
    parser.add_argument(
        '-x', '--fail-fast',
        action='store_true',
        help='Stop on first test failure'
    )

    args = parser.parse_args()

    # Check pytest is installed
    try:
        import pytest
    except ImportError:
        print("❌ Error: pytest not installed")
        print()
        print("Install with:")
        print("  pip install pytest pytest-cov")
        sys.exit(1)

    # Run tests
    exit_code = run_tests(args)
    sys.exit(exit_code)


if __name__ == "__main__":
    main()
