import sys
import argparse
import traceback
from pathlib import Path
from src.agent import AICodingAgent
from src.config import Config
from src.errors import (
    AgentError,
    BudgetExhaustedError,
    ConfigurationError,
    FileOperationError,
    LLMError,
)

API_KEYS = {
    "anthropic": ("ANTHROPIC_API_KEY", Config.ANTHROPIC_API_KEY),
    "openai": ("OPENAI_API_KEY", Config.OPENAI_API_KEY),
    "gemini": ("GEMINI_API_KEY", Config.GEMINI_API_KEY),
}


def print_header(title: str):
    print("\n" + "=" * 60)
    print(title)
    print("=" * 60)


def check_api_configuration(args) -> None:
    """Exit with guidance when the configured provider has no API key."""
    if Config.LLM_PROVIDER not in API_KEYS:
        print_header("Configuration Error")
        print(f"Unsupported LLM_PROVIDER: {Config.LLM_PROVIDER}")
        print(f"Supported providers: {', '.join(sorted(API_KEYS))}")
        sys.exit(1)
    
    env_var, api_key = API_KEYS[Config.LLM_PROVIDER]
    if api_key:
        return
    
    print_header("Configuration Error")
    print(f"{env_var} is not set in your .env file.")
    print("\nOptions:")
    print(f"1. Add your {Config.LLM_PROVIDER} API key to .env file:")
    print(f"   {env_var}=your_api_key_here")
    print("2. Or use demo mode (no API required):")
    print(f"   python main_demo.py {args.repo_path} \"{args.request}\"")
    sys.exit(1)


def save_log(agent: AICodingAgent, log_output: str) -> None:
    """Save the execution log without masking the run's own outcome."""
    try:
        agent.save_execution_log(log_output)
    except FileOperationError as e:
        print(f"[WARN] Could not save execution log: {e}")


def main():
    parser = argparse.ArgumentParser(description="AI Coding Agent - Automate codebase modifications")
    parser.add_argument("repo_path", help="Path to the target repository")
    parser.add_argument("request", help="User request for the agent to implement")
    parser.add_argument("--log-output", help="Path to save execution log", default="execution_log.json")
    parser.add_argument(
        "--traceback",
        action="store_true",
        help="Print the full traceback for unexpected errors"
    )
    
    args = parser.parse_args()
    
    # Validate repository path
    repo_path = Path(args.repo_path)
    if not repo_path.exists():
        print(f"Error: Repository path does not exist: {args.repo_path}")
        sys.exit(1)
    
    if not repo_path.is_dir():
        print(f"Error: Repository path is not a directory: {args.repo_path}")
        sys.exit(1)
    
    print("AI Coding Agent")
    print("=" * 60)
    print(f"Repository: {args.repo_path}")
    print(f"Request: {args.request}")
    print("=" * 60)
    
    check_api_configuration(args)
    
    # Initialize the agent
    try:
        agent = AICodingAgent(str(repo_path))
    except AgentError as e:
        print_header("Initialization Error")
        print(f"{e}")
        sys.exit(1)
    
    # Process the request
    try:
        result = agent.process_request(args.request)
    except BudgetExhaustedError as e:
        save_log(agent, args.log_output)
        print_header("Budget Error")
        print(f"{e}")
        print("\nOptions:")
        print("1. Add credits to your LLM provider account")
        print("2. Use a lower model tier in .env: MODEL_TIER=medium or MODEL_TIER=low")
        print("3. Use demo mode (no API required):")
        print(f"   python main_demo.py {args.repo_path} \"{args.request}\"")
        sys.exit(1)
    except ConfigurationError as e:
        print_header("Configuration Error")
        print(f"{e}")
        print("\nPlease check your .env file configuration and try again.")
        sys.exit(1)
    except LLMError as e:
        save_log(agent, args.log_output)
        print_header("LLM Error")
        print(f"{e}")
        sys.exit(1)
    except AgentError as e:
        save_log(agent, args.log_output)
        print_header("Agent Error")
        print(f"{e}")
        sys.exit(1)
    except KeyboardInterrupt:
        save_log(agent, args.log_output)
        print_header("Interrupted")
        print("The run was cancelled before it finished.")
        sys.exit(130)
    except Exception as e:
        save_log(agent, args.log_output)
        print_header("Unexpected Error")
        print(f"An unexpected error occurred ({type(e).__name__}): {e}")
        if args.traceback:
            traceback.print_exc()
        else:
            print("Re-run with --traceback for the full stack trace.")
        sys.exit(1)
    
    save_log(agent, args.log_output)
    
    if result['success']:
        print_header("Agent completed successfully!")
        sys.exit(0)
    
    print_header("Agent encountered errors during execution")
    for failure in result['failures']:
        print(f"  - {failure['file']}: {failure['error']}")
    sys.exit(1)

if __name__ == "__main__":
    main()
