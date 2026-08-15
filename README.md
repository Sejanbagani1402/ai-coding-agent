# AI Coding Agent

A Python-based AI agent that automatically explores codebases, analyzes code using LLMs, and implements product requirements with minimal user guidance.

## Architecture

The agent follows a modular architecture with clear separation of concerns:

### Core Components

```
┌─────────────────────────────────────────────────────────────┐
│                      Main Entry Point                        │
│                         main.py                              │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│                    Agent Orchestrator                         │
│                      agent.py                                │
│  - Coordinates workflow                                     │
│  - Manages execution pipeline                                │
│  - Handles budget management                                │
│  - Maintains execution logs                                  │
└────┬──────────────────────┬─────────────────────────────────┘
     │                      │
     ▼                      ▼
┌─────────────┐      ┌──────────────┐
│  Repository │      │   LLM Client │
│  Explorer   │      │              │
└─────────────┘      └──────────────┘
     │                      │
     │                      │
     ▼                      ▼
┌─────────────┐      ┌──────────────┐
│ File System │      │   LLM APIs   │
│  Access     │      │              │
└─────────────┘      └──────────────┘
```

### Component Responsibilities

**Repository Explorer** (`repository_explorer.py`)
- Scans directory structures recursively
- Identifies relevant files by extension and pattern
- Reads file contents with encoding error handling
- Filters out build artifacts and dependency directories
- Generates repository summaries and metadata

**LLM Client** (`llm_client.py`)
- Abstracts multiple LLM providers (OpenAI, Anthropic, Gemini)
- Handles code analysis and code generation requests
- Manages multi-tier model selection for budget optimization
- Provides automatic tier switching on budget exhaustion
- Parses structured JSON responses from LLMs

**File Modifier** (`file_modifier.py`)
- Safe file modification with automatic backup creation
- Maintains backup directory for rollbacks
- Provides file writing, deletion, and restoration
- Ensures data integrity during modifications

**Agent Orchestrator** (`agent.py`)
- Coordinates the complete 5-step workflow
- Manages budget-aware LLM interactions
- Implements automatic tier switching on budget errors
- Maintains comprehensive execution logs
- Generates implementation summaries

**Configuration** (`config.py`)
- Centralized environment variable management
- Multi-provider model configuration
- Tier-based model selection (high/medium/low)
- API key validation and management

## Agent Workflow

The agent executes a systematic 5-step workflow:

### Step 1: Repository Exploration
```
Input: Repository path
Process:
  - Recursive directory scanning
  - File type identification and counting
  - Metadata collection (size, extension, path)
  - Filtering of ignored directories (.git, node_modules, etc.)
Output: Repository structure summary
```

### Step 2: File Identification
```
Input: Repository structure
Process:
  - Prioritization by file extension (.js, .py, .ts, .java, .go, .rs)
  - Content reading with UTF-8 encoding
  - Relevance scoring based on project type
  - Token limit management to prevent overflow
Output: Relevant files with contents
```

### Step 3: Codebase Analysis & Planning
```
Input: Repository structure + file contents + user request
Process:
  - LLM analysis of codebase context
  - Understanding of existing patterns and conventions
  - Generation of detailed implementation plan
  - Identification of files requiring modification
  - Determination of implementation approach
Output: Structured execution plan (JSON)
```

### Step 4: Implementation
```
Input: Execution plan
Process:
  - Iterative file modification
  - For each file:
    - Read current content
    - Generate modified code using LLM
    - Create backup
    - Write modified content
    - Handle budget errors with tier switching
  - Error handling and rollback capability
Output: Modified files with backups
```

### Step 5: Summary Generation
```
Input: Execution results
Process:
  - Compilation of changes made
  - Generation of implementation summary
  - Creation of execution log
  - Backup location documentation
Output: Comprehensive summary report
```

## Repository Exploration Strategy

### Directory Scanning Algorithm

```python
def scan_repository(path):
    ignored_dirs = {'.git', 'node_modules', '__pycache__', '.venv', 
                    'venv', 'dist', 'build', '.ai_agent_backups'}
    
    for root, dirs, files in os.walk(path):
        # Filter ignored directories in-place
        dirs[:] = [d for d in dirs if d not in ignored_dirs]
        
        for file in files:
            if not is_ignored(file):
                collect_file_metadata(root, file)
```

### File Prioritization Heuristics

1. **Extension-based prioritization**: Source code files are prioritized over configuration files
2. **Project type detection**: Language-specific extensions are prioritized based on detected project type
3. **Size limits**: Large files (>100KB) are skipped to prevent token overflow
4. **Binary file detection**: Files with binary extensions are automatically excluded

### Content Reading Strategy

- **Encoding**: UTF-8 with fallback to latin-1
- **Error handling**: Graceful degradation on unreadable files
- **Token estimation**: Approximate token counting for LLM limit management
- **Content truncation**: Intelligent truncation of large files while preserving structure

## Assumptions & Trade-offs

### Assumptions

1. **Standard Project Structures**: The agent assumes conventional project layouts with recognizable file extensions. Unconventional structures may require manual file specification.

2. **LLM Code Understanding**: The agent relies on LLMs having sufficient understanding of various programming languages and frameworks. Domain-specific or highly specialized code may challenge the LLM's capabilities.

3. **API Access Stability**: Users must have valid API keys and sufficient credits. Rate limits and service outages are not handled automatically.

4. **Git Integration**: The agent does not integrate with Git directly. Users must manually commit changes after reviewing modifications.

5. **Test Coverage**: The agent assumes existing tests will catch regressions. It does not run tests automatically or validate functionality.

6. **File Permissions**: The agent assumes read/write permissions in the target repository. Permission errors are not automatically resolved.

### Trade-offs

1. **Flexibility vs. Specificity**: The language-agnostic design may lack deep understanding of framework-specific best practices compared to specialized tools.

2. **Automation vs. Control**: Full automation with minimal user guidance reduces fine-grained control over implementation details.

3. **Cost vs. Quality**: Advanced LLMs (GPT-4, Claude 3.5) provide better results but at higher cost. Multi-tier system balances this but requires user configuration.

4. **Token Limits vs. Completeness**: Large codebases require file selection heuristics to stay within token limits, potentially missing relevant files.

5. **Backup Safety vs. Disk Space**: Automatic backups provide safety but consume disk space. No automatic cleanup mechanism is implemented.

6. **Speed vs. Thoroughness**: Sequential file processing ensures safety but is slower than parallel approaches.

## Code Quality Principles

### Design Patterns

1. **Single Responsibility**: Each component has one clear purpose
2. **Dependency Injection**: LLM clients are injected, allowing easy testing and provider switching
3. **Strategy Pattern**: Different LLM providers implement the same interface
4. **Template Method**: The agent workflow defines the skeleton, with pluggable steps

### Error Handling

All failures are raised as typed exceptions from `src/errors.py` (`AgentError` is the
root, with `ConfigurationError`, `LLMError`/`BudgetExhaustedError`/`AuthenticationError`/
`RateLimitError`/`LLMResponseError` and `FileOperationError`/`FileReadError`/
`FileWriteError`/`BackupError` beneath it). Provider SDK errors are translated and
re-raised with `raise ... from e` so the original cause stays in the traceback.

```python
# Callers select the failure mode they can handle
try:
    result = agent.process_request(request)
except BudgetExhaustedError as e:
    suggest_lower_tier_or_demo_mode(e)
except ConfigurationError as e:
    ask_user_to_fix_env(e)
except AgentError as e:
    report_failure(e)
```

Rules the code follows:

- File and LLM helpers raise on failure instead of returning `None`/`False`; only
  `FileHandler.try_read_file` returns `None`, and it logs why.
- A file that cannot be modified is recorded in `result["failures"]`, and
  `result["success"]` is `False` (entrypoints then exit non-zero).
- A failed backup aborts the write so the original file is never overwritten.
- Unexpected exceptions are never converted into a success path; run entrypoints with
  `--traceback` to see the full stack trace.

### Configuration Management

- Environment-based configuration (.env files)
- Type-safe configuration access
- Default values for all settings
- Validation at startup

### Testing Strategy

- Unit tests for individual components
- Integration tests for workflow
- Mock LLM responses for testing without API costs
- Budget handling tests without actual API calls
- Error propagation tests (`python test_error_handling.py`) covering malformed LLM
  responses, unreadable/unwritable files and failed backups

## Budget Management

### Multi-Tier System

The agent implements a three-tier model system for cost optimization:

**High Tier**: Best quality, highest cost
- OpenAI: GPT-4
- Anthropic: Claude 3.5 Sonnet
- Gemini: Gemini 1.5 Pro

**Medium Tier**: Balanced quality/cost
- OpenAI: GPT-4 Turbo
- Anthropic: Claude 3 Sonnet
- Gemini: Gemini 1.5 Flash

**Low Tier**: Cost-effective, good performance
- OpenAI: GPT-3.5 Turbo
- Anthropic: Claude 3 Haiku
- Gemini: Gemini 1.5 Flash

### Automatic Tier Switching

When budget errors occur:
1. Detect budget exhaustion from API responses
2. Check if lower tier is available
3. Prompt user for tier switch (interactive mode)
4. Automatically switch for implementation phase
5. Log tier changes for transparency

## Installation & Usage

### Setup

```bash
# Install dependencies
pip install -r requirements.txt

# Configure environment variables
cp .env.example .env
# Edit .env with your API keys
```

### Configuration

```bash
# Choose provider
LLM_PROVIDER=anthropic  # or "openai" or "gemini"

# Set API key for chosen provider
ANTHROPIC_API_KEY=your_key_here

# Set model tier
MODEL_TIER=medium  # "high", "medium", or "low"
```

### Running the Agent

**Demo Mode** (No API required):
```bash
python main_demo.py <repo_path> "<user_request>"
```

**Production Mode** (With API):
```bash
python main.py <repo_path> "<user_request>"
```

## Extension Points

The agent can be extended by:

1. **Adding New LLM Providers**: Implement the LLM client interface
2. **Custom File Analysis**: Add methods to RepositoryExplorer
3. **Advanced Modification**: Enhance FileModifier capabilities
4. **Custom Workflows**: Modify Agent orchestrator
5. **Custom Prompts**: Configure system prompts for specific use cases

## Limitations

1. Does not automatically run tests or build processes
2. May not handle very large monorepos efficiently
3. Requires manual review of generated code changes
4. Dependent on LLM provider availability and pricing
5. Cannot handle binary files or non-text resources
6. Limited support for highly domain-specific languages

## Future Enhancements

Potential improvements for future versions:

1. **Test Execution**: Integrate automated test running and validation
2. **Git Integration**: Automatic commit handling and branch management
3. **Incremental Analysis**: Cache and reuse analysis results
4. **Interactive Mode**: Allow user intervention during execution
5. **Dependency Analysis**: Understand and handle package dependencies
6. **Parallel Processing**: Speed up large codebase analysis
7. **One-click Rollback**: Simplified rollback to previous state
