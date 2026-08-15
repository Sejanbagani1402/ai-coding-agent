"""Shared command line plumbing for the agent entry points."""

import argparse
import sys
from pathlib import Path
from typing import List, Optional

from src.agent import AICodingAgent
from src.llm.protocol import LLMClientProtocol
from src.utils.console import print_section


def parse_args(description: str) -> argparse.Namespace:
    """Parse the command line arguments common to every entry point."""
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("repo_path", help="Path to the target repository")
    parser.add_argument("request", help="User request for the agent to implement")
    parser.add_argument("--log-output", help="Path to save execution log", default="execution_log.json")
    return parser.parse_args()


def validate_repo_path(repo_path: str) -> Path:
    """Validate that the given path is an existing directory, or exit."""
    path = Path(repo_path)
    if not path.exists():
        print(f"Error: Repository path does not exist: {repo_path}")
        sys.exit(1)

    if not path.is_dir():
        print(f"Error: Repository path is not a directory: {repo_path}")
        sys.exit(1)

    return path


def create_agent(repo_path: Path, llm_client: Optional[LLMClientProtocol] = None) -> AICodingAgent:
    """Instantiate the agent, exiting with a message when initialization fails."""
    try:
        return AICodingAgent(str(repo_path), llm_client)
    except Exception as e:
        print(f"Error initializing agent: {e}")
        sys.exit(1)


def run_agent(agent: AICodingAgent, request: str, log_output: str, success_notes: Optional[List[str]] = None):
    """Process a request, save the execution log and exit with the matching status."""
    result = agent.process_request(request)
    agent.save_execution_log(log_output)

    if result["success"]:
        print_section("Agent completed successfully!", success_notes, leading_newline=True)
        sys.exit(0)

    print_section("Agent encountered errors during execution", leading_newline=True)
    sys.exit(1)
