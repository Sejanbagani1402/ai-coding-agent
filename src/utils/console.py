"""Console output helpers shared across the CLI entry points and the agent."""

from typing import List, Optional

SEPARATOR_WIDTH = 60
SEPARATOR = "=" * SEPARATOR_WIDTH


def print_separator():
    """Print a horizontal separator line."""
    print(SEPARATOR)


def print_section(title: str, lines: Optional[List[str]] = None, leading_newline: bool = False):
    """Print a titled section framed by separators, followed by optional body lines."""
    if leading_newline:
        print()
    print_separator()
    print(title)
    print_separator()
    for line in lines or []:
        print(line)


def demo_mode_command(repo_path: str, request: str) -> str:
    """Build the demo mode command line suggested when the API cannot be used."""
    return f'python main_demo.py {repo_path} "{request}"'


def print_budget_options(repo_path: str = "<repo_path>", request: str = "<user_request>"):
    """Print the options available to a user whose LLM budget is exhausted."""
    print("Options:")
    print("1. Add credits to your LLM provider account")
    print("2. Use demo mode (no API required):")
    print(f"   {demo_mode_command(repo_path, request)}")
