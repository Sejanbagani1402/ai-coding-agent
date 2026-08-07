import sys
import argparse
from pathlib import Path
from src.agent import AICodingAgent
from src.config import Config


def main():
    parser = argparse.ArgumentParser(description="AI Coding Agent - Automate codebase modifications")
    parser.add_argument("repo_path", help="Path to the target repository")
    parser.add_argument("request", help="User request for the agent to implement")
    parser.add_argument("--log-output", help="Path to save execution log", default="execution_log.json")
    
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
    
    # Check API configuration
    if Config.LLM_PROVIDER == "anthropic" and not Config.ANTHROPIC_API_KEY:
        print("\n" + "=" * 60)
        print("Configuration Error")
        print("=" * 60)
        print("ANTHROPIC_API_KEY is not set in your .env file.")
        print("\nOptions:")
        print("1. Add your Anthropic API key to .env file:")
        print("   ANTHROPIC_API_KEY=your_api_key_here")
        print("2. Or use demo mode (no API required):")
        print("   python main_demo.py", args.repo_path, f'"{args.request}"')
        sys.exit(1)
    elif Config.LLM_PROVIDER == "openai" and not Config.OPENAI_API_KEY:
        print("\n" + "=" * 60)
        print("Configuration Error")
        print("=" * 60)
        print("OPENAI_API_KEY is not set in your .env file.")
        print("\nOptions:")
        print("1. Add your OpenAI API key to .env file:")
        print("   OPENAI_API_KEY=your_api_key_here")
        print("2. Or use demo mode (no API required):")
        print("   python main_demo.py", args.repo_path, f'"{args.request}"')
        sys.exit(1)
    elif Config.LLM_PROVIDER == "gemini" and not Config.GEMINI_API_KEY:
        print("\n" + "=" * 60)
        print("Configuration Error")
        print("=" * 60)
        print("GEMINI_API_KEY is not set in your .env file.")
        print("\nOptions:")
        print("1. Add your Gemini API key to .env file:")
        print("   GEMINI_API_KEY=your_api_key_here")
        print("2. Or use demo mode (no API required):")
        print("   python main_demo.py", args.repo_path, f'"{args.request}"')
        sys.exit(1)
    
    # Initialize the agent
    try:
        agent = AICodingAgent(str(repo_path))
    except Exception as e:
        print(f"Error initializing agent: {e}")
        sys.exit(1)
    
    # Process the request
    try:
        result = agent.process_request(args.request)
        
        # Save execution log
        agent.save_execution_log(args.log_output)
        
        if result['success']:
            print("\n" + "=" * 60)
            print("Agent completed successfully!")
            print("=" * 60)
            sys.exit(0)
        else:
            print("\n" + "=" * 60)
            print("Agent encountered errors during execution")
            print("=" * 60)
            sys.exit(1)
            
    except RuntimeError as e:
        error_msg = str(e)
        if "BUDGET_ERROR" in error_msg or "exhausted" in error_msg.lower():
            print(f"\n" + "=" * 60)
            print("Budget Error")
            print("=" * 60)
            print(f"{e}")
            print("\nOptions:")
            print("1. Add credits to your LLM provider account")
            print("2. Use a lower model tier in .env: MODEL_TIER=medium or MODEL_TIER=low")
            print("3. Use demo mode (no API required):")
            print(f"   python main_demo.py {args.repo_path} \"{args.request}\"")
            sys.exit(1)
        else:
            print(f"\n" + "=" * 60)
            print("Configuration Error")
            print("=" * 60)
            print(f"{e}")
            print("\nPlease check your .env file configuration and try again.")
            sys.exit(1)
    except Exception as e:
        print(f"\n" + "=" * 60)
        print("Unexpected Error")
        print("=" * 60)
        print(f"An unexpected error occurred: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
