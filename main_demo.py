import sys
from src.cli import create_agent, parse_args, run_agent, validate_repo_path
from src.llm.demo_client import DEMO_RUN_NOTES, DemoLLMClient
from src.utils.console import print_section, print_separator


def main():
    args = parse_args("AI Coding Agent - Demo Mode (No API Required)")
    repo_path = validate_repo_path(args.repo_path)

    print_section("AI Coding Agent - DEMO MODE", [
        "Using simulated LLM responses (no API required)",
        f"Repository: {args.repo_path}",
        f"Request: {args.request}"
    ])
    print_separator()

    agent = create_agent(repo_path, DemoLLMClient())

    try:
        run_agent(agent, args.request, args.log_output, success_notes=[""] + DEMO_RUN_NOTES)
    except Exception as e:
        print_section("Unexpected Error", [f"An unexpected error occurred: {e}"], leading_newline=True)
        sys.exit(1)

if __name__ == "__main__":
    main()
