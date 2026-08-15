import sys
from src.cli import create_agent, parse_args, run_agent, validate_repo_path
from src.config import Config
from src.utils.console import demo_mode_command, print_budget_options, print_section, print_separator


def check_api_configuration(repo_path: str, request: str):
    """Ensure the configured provider has an API key, or explain how to proceed."""
    provider = Config.LLM_PROVIDER
    api_key_env_var = Config.get_api_key_env_var(provider)
    if not api_key_env_var or Config.get_api_key(provider):
        return

    print_section("Configuration Error", [
        f"{api_key_env_var} is not set in your .env file.",
        "",
        "Options:",
        f"1. Add your {Config.get_provider_display_name(provider)} API key to .env file:",
        f"   {api_key_env_var}=your_api_key_here",
        "2. Or use demo mode (no API required):",
        f"   {demo_mode_command(repo_path, request)}"
    ], leading_newline=True)
    sys.exit(1)


def main():
    args = parse_args("AI Coding Agent - Automate codebase modifications")
    repo_path = validate_repo_path(args.repo_path)

    print_section("AI Coding Agent", [
        f"Repository: {args.repo_path}",
        f"Request: {args.request}"
    ])
    print_separator()

    check_api_configuration(args.repo_path, args.request)

    agent = create_agent(repo_path)

    try:
        run_agent(agent, args.request, args.log_output)
    except RuntimeError as e:
        error_msg = str(e)
        if "BUDGET_ERROR" in error_msg or "exhausted" in error_msg.lower():
            print_section("Budget Error", [str(e), ""], leading_newline=True)
            print_budget_options(args.repo_path, args.request)
            sys.exit(1)
        else:
            print_section("Configuration Error", [
                str(e),
                "",
                "Please check your .env file configuration and try again."
            ], leading_newline=True)
            sys.exit(1)
    except Exception as e:
        print_section("Unexpected Error", [f"An unexpected error occurred: {e}"], leading_newline=True)
        sys.exit(1)

if __name__ == "__main__":
    main()
