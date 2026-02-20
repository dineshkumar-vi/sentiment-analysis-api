#!/usr/bin/env python3
"""
FNMA MBS Agent Verification Script

This script verifies that the FNMA MBS Sentiment Analysis Agent
is properly installed and configured.
"""

import os
import sys
from pathlib import Path

# Colors for terminal output
GREEN = '\033[92m'
RED = '\033[91m'
YELLOW = '\033[93m'
BLUE = '\033[94m'
RESET = '\033[0m'


def print_header(text: str):
    """Print a formatted header."""
    print(f"\n{BLUE}{'=' * 80}{RESET}")
    print(f"{BLUE}{text.center(80)}{RESET}")
    print(f"{BLUE}{'=' * 80}{RESET}\n")


def print_success(text: str):
    """Print success message."""
    print(f"{GREEN}✓ {text}{RESET}")


def print_error(text: str):
    """Print error message."""
    print(f"{RED}✗ {text}{RESET}")


def print_warning(text: str):
    """Print warning message."""
    print(f"{YELLOW}⚠ {text}{RESET}")


def check_file_exists(file_path: str) -> bool:
    """Check if a file exists."""
    return Path(file_path).exists()


def verify_installation():
    """Verify that all FNMA MBS agent files are installed."""
    print_header("FNMA MBS Agent Installation Verification")

    project_root = Path(__file__).parent.parent
    all_ok = True

    # Core agent files
    print(f"{BLUE}Checking Core Agent Files:{RESET}")
    core_files = [
        "src/fnma_sentiment_analysis/Core/fnma_mbs_agent/__init__.py",
        "src/fnma_sentiment_analysis/Core/fnma_mbs_agent/FNMAMBSAgent.py",
        "src/fnma_sentiment_analysis/Core/fnma_mbs_agent/config.py",
        "src/fnma_sentiment_analysis/Core/chat_agent/tools/fnma_mbs_sentiment_tool.py",
    ]

    for file_path in core_files:
        full_path = project_root / file_path
        if check_file_exists(full_path):
            print_success(f"{file_path}")
        else:
            print_error(f"{file_path} - MISSING!")
            all_ok = False

    # Test files
    print(f"\n{BLUE}Checking Test Files:{RESET}")
    test_files = [
        "test/fnma_mbs_agent_test.py",
    ]

    for file_path in test_files:
        full_path = project_root / file_path
        if check_file_exists(full_path):
            print_success(f"{file_path}")
        else:
            print_error(f"{file_path} - MISSING!")
            all_ok = False

    # Example files
    print(f"\n{BLUE}Checking Example Files:{RESET}")
    example_files = [
        "examples/fnma_mbs_sentiment_example.py",
    ]

    for file_path in example_files:
        full_path = project_root / file_path
        if check_file_exists(full_path):
            print_success(f"{file_path}")
        else:
            print_error(f"{file_path} - MISSING!")
            all_ok = False

    # Documentation files
    print(f"\n{BLUE}Checking Documentation Files:{RESET}")
    doc_files = [
        "docs/FNMA_MBS_SENTIMENT_ANALYSIS.md",
        "docs/FNMA_MBS_QUICK_START.md",
        "README_FNMA_MBS.md",
    ]

    for file_path in doc_files:
        full_path = project_root / file_path
        if check_file_exists(full_path):
            print_success(f"{file_path}")
        else:
            print_error(f"{file_path} - MISSING!")
            all_ok = False

    return all_ok


def verify_dependencies():
    """Verify that required dependencies are installed."""
    print_header("Dependency Verification")

    dependencies = {
        "pypdf": "pypdf",
        "langchain_openai": "langchain-openai",
        "langchain_core": "langchain-core",
        "langgraph": "langgraph",
        "dotenv": "python-dotenv"
    }

    all_ok = True

    for module_name, package_name in dependencies.items():
        try:
            __import__(module_name)
            print_success(f"{package_name} is installed")
        except ImportError:
            print_error(f"{package_name} is NOT installed")
            print(f"         Install with: pip install {package_name}")
            all_ok = False

    return all_ok


def verify_configuration():
    """Verify configuration and environment variables."""
    print_header("Configuration Verification")

    all_ok = True

    # Check for .env file
    project_root = Path(__file__).parent.parent
    env_file = project_root / ".env"

    if env_file.exists():
        print_success(".env file exists")

        # Check for OPENAI_API_KEY
        with open(env_file) as f:
            content = f.read()
            if "OPENAI_API_KEY" in content:
                print_success("OPENAI_API_KEY is set in .env")
            else:
                print_warning("OPENAI_API_KEY not found in .env file")
                print("         Add: OPENAI_API_KEY=your-key-here")
                all_ok = False
    else:
        print_warning(".env file not found")
        print("         Create .env file with: OPENAI_API_KEY=your-key-here")
        all_ok = False

    return all_ok


def verify_agent_registration():
    """Verify that the agent is properly registered."""
    print_header("Agent Registration Verification")

    try:
        # Add project to path
        project_root = Path(__file__).parent.parent
        sys.path.insert(0, str(project_root))

        # Try to import the agent
        from src.fnma_sentiment_analysis.Core import get_agent, get_all_agent_info

        # Check if agent is registered
        agents = get_all_agent_info()
        agent_keys = [agent.key for agent in agents]

        if "fnma_mbs_sentiment_analysis" in agent_keys:
            print_success("Agent 'fnma_mbs_sentiment_analysis' is registered")

            # Try to get the agent
            try:
                agent = get_agent("fnma_mbs_sentiment_analysis")
                print_success("Agent can be instantiated successfully")
                return True
            except Exception as e:
                print_error(f"Failed to instantiate agent: {e}")
                return False
        else:
            print_error("Agent 'fnma_mbs_sentiment_analysis' is NOT registered")
            print(f"         Available agents: {agent_keys}")
            return False

    except ImportError as e:
        print_error(f"Failed to import agent modules: {e}")
        return False
    except Exception as e:
        print_error(f"Unexpected error: {e}")
        return False


def print_summary(checks: dict):
    """Print summary of verification results."""
    print_header("Verification Summary")

    all_passed = all(checks.values())

    for check_name, passed in checks.items():
        if passed:
            print_success(f"{check_name}: PASSED")
        else:
            print_error(f"{check_name}: FAILED")

    print("\n" + "=" * 80 + "\n")

    if all_passed:
        print(f"{GREEN}✓ All checks passed! FNMA MBS Agent is ready to use.{RESET}\n")
        print("Next steps:")
        print("  1. Run test: python test/fnma_mbs_agent_test.py")
        print("  2. Try examples: python examples/fnma_mbs_sentiment_example.py")
        print("  3. Read docs: docs/FNMA_MBS_QUICK_START.md")
    else:
        print(f"{RED}✗ Some checks failed. Please fix the issues above.{RESET}\n")
        print("Common fixes:")
        print("  - Install dependencies: pip install -r requirements.txt")
        print("  - Set API key in .env: OPENAI_API_KEY=your-key-here")
        print("  - Verify all files are present")

    print("\n" + "=" * 80 + "\n")


def main():
    """Run all verification checks."""
    print(f"\n{BLUE}FNMA MBS Sentiment Analysis Agent{RESET}")
    print(f"{BLUE}Verification Script{RESET}\n")

    checks = {
        "Installation": verify_installation(),
        "Dependencies": verify_dependencies(),
        "Configuration": verify_configuration(),
        "Agent Registration": verify_agent_registration(),
    }

    print_summary(checks)

    # Return exit code
    return 0 if all(checks.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
