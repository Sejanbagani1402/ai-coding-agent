import sys
import argparse
import json
import traceback
from pathlib import Path
from src.agent import AICodingAgent
from src.errors import AgentError, FileOperationError
from src.llm.client import LLMClient
from src.config import Config


class DemoLLMClient(LLMClient):
    """Mock LLM client that provides predefined responses for demonstration."""
    
    def __init__(self):
        # Skip the parent init to avoid API key validation
        self.provider = "demo"
        self.model_tier = Config.DEFAULT_TIER
        self.model = "demo-model"
    
    def generate_response(self, prompt: str, system_prompt: str = None) -> str:
        """Generate simulated responses based on the prompt context."""
        
        if "analyze_codebase" in prompt.lower() or "execution plan" in prompt.lower():
            return self._get_analysis_response()
        elif "generate_code_changes" in prompt.lower():
            return self._get_code_change_response(prompt)
        else:
            return "Demo mode: Simulated LLM response"
    
    def analyze_codebase(self, file_structure: str, relevant_files: dict, user_request: str) -> dict:
        """Simulate codebase analysis for the notes app improvement task."""
        
        return {
            "understanding": "The codebase is a Node.js Express application with MongoDB for a simple note-taking service. It has a basic CRUD API for notes with title and content fields. The user wants to improve organization and search capabilities.",
            "plan": [
                "Step 1: Add a 'tags' field to the Note model to enable categorization",
                "Step 2: Update the create controller to handle tags in note creation",
                "Step 3: Update the update controller to handle tags in note updates",
                "Step 4: Add search functionality to find notes by tags",
                "Step 5: Add search functionality to find notes by content/title",
                "Step 6: Update routes to include the new search endpoints"
            ],
            "files_to_modify": [
                {
                    "file": "app/models/note.model.js",
                    "reason": "Need to add tags array field to the Note schema",
                    "changes": "Add 'tags: [String]' field to the NoteSchema definition"
                },
                {
                    "file": "app/controllers/note.controller.js",
                    "reason": "Need to handle tags in create/update operations and add search methods",
                    "changes": "Update create() and update() to handle tags parameter. Add searchByTags() and searchByContent() methods for search functionality."
                },
                {
                    "file": "app/routes/note.routes.js",
                    "reason": "Need to register the new search endpoints",
                    "changes": "Add GET /notes/search/tags and GET /notes/search/content routes"
                }
            ],
            "implementation_approach": "The approach adds a tags array field to notes for categorization and implements two search endpoints: one for tag-based filtering and one for content/title search using regex. This maintains backward compatibility as tags are optional."
        }
    
    def generate_code_changes(self, file_path: str, current_content: str, change_description: str) -> str:
        """Generate code changes based on the file being modified."""
        
        if "note.model.js" in file_path:
            return self._get_modified_note_model(current_content)
        elif "note.controller.js" in file_path:
            return self._get_modified_note_controller(current_content)
        elif "note.routes.js" in file_path:
            return self._get_modified_note_routes(current_content)
        else:
            return current_content
    
    def _get_analysis_response(self) -> str:
        """Get the simulated analysis response."""
        analysis = self.analyze_codebase("", {}, "")
        return json.dumps(analysis, indent=2)
    
    def _get_modified_note_model(self, current_content: str) -> str:
        """Generate the modified note model with tags field."""
        if "tags: [String]" in current_content:
            return current_content  # Already modified
        
        # Add tags field to the schema
        modified = current_content.replace(
            "const NoteSchema = mongoose.Schema({\n    title: String,\n    content: String\n}, {",
            "const NoteSchema = mongoose.Schema({\n    title: String,\n    content: String,\n    tags: [String]\n}, {"
        )
        return modified
    
    def _get_modified_note_controller(self, current_content: str) -> str:
        """Generate the modified note controller with tags support and search methods."""
        if "searchByTags" in current_content:
            return current_content  # Already modified
        
        # Add tags to create operation
        modified = current_content.replace(
            "const note = new Note({\n        title: req.body.title || \"Untitled Note\", \n        content: req.body.content\n    });",
            "const note = new Note({\n        title: req.body.title || \"Untitled Note\", \n        content: req.body.content,\n        tags: req.body.tags || []\n    });"
        )
        
        # Add tags to update operation
        modified = modified.replace(
            "Note.findByIdAndUpdate(req.params.noteId, {\n        title: req.body.title || \"Untitled Note\",\n        content: req.body.content\n    }, {new: true})",
            "Note.findByIdAndUpdate(req.params.noteId, {\n        title: req.body.title || \"Untitled Note\",\n        content: req.body.content,\n        tags: req.body.tags || []\n    }, {new: true})"
        )
        
        # Add search methods at the end
        search_methods = '''
// Search notes by tags
exports.searchByTags = (req, res) => {
    const tags = req.query.tags ? req.query.tags.split(',') : [];
    
    if (tags.length === 0) {
        return res.status(400).send({
            message: "Please provide tags to search"
        });
    }
    
    Note.find({ tags: { $in: tags } })
    .then(notes => {
        res.send(notes);
    }).catch(err => {
        res.status(500).send({
            message: err.message || "Some error occurred while searching notes by tags."
        });
    });
};

// Search notes by content or title
exports.searchByContent = (req, res) => {
    const query = req.query.q;
    
    if (!query) {
        return res.status(400).send({
            message: "Please provide a search query"
        });
    }
    
    Note.find({
        $or: [
            { title: { $regex: query, $options: 'i' } },
            { content: { $regex: query, $options: 'i' } }
        ]
    })
    .then(notes => {
        res.send(notes);
    }).catch(err => {
        res.status(500).send({
            message: err.message || "Some error occurred while searching notes by content."
        });
    });
};'''
        
        # Add search methods before the last closing brace
        modified = modified.rstrip()
        if modified.endswith('};'):
            modified = modified[:-2] + search_methods + '\n};'
        
        return modified
    
    def _get_modified_note_routes(self, current_content: str) -> str:
        """Generate the modified note routes with search endpoints."""
        if "search/tags" in current_content:
            return current_content  # Already modified
        
        # Add search routes
        modified = current_content.replace(
            "// Delete a Note with noteId\n    app.delete('/notes/:noteId', notes.delete);\n}",
            "// Delete a Note with noteId\n    app.delete('/notes/:noteId', notes.delete);\n\n    // Search notes by tags\n    app.get('/notes/search/tags', notes.searchByTags);\n\n    // Search notes by content or title\n    app.get('/notes/search/content', notes.searchByContent);\n}"
        )
        return modified


def save_log(agent: AICodingAgent, log_output: str) -> None:
    """Save the execution log without masking the run's own outcome."""
    try:
        agent.save_execution_log(log_output)
    except FileOperationError as e:
        print(f"[WARN] Could not save execution log: {e}")


def main():
    parser = argparse.ArgumentParser(description="AI Coding Agent - Demo Mode (No API Required)")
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
    
    print("AI Coding Agent - DEMO MODE")
    print("=" * 60)
    print("Using simulated LLM responses (no API required)")
    print(f"Repository: {args.repo_path}")
    print(f"Request: {args.request}")
    print("=" * 60)
    
    # Initialize the agent with demo LLM client
    try:
        agent = AICodingAgent(str(repo_path), llm_client=DemoLLMClient())
    except AgentError as e:
        print(f"Error initializing agent: {e}")
        sys.exit(1)
    
    # Process the request
    try:
        result = agent.process_request(args.request)
    except AgentError as e:
        save_log(agent, args.log_output)
        print("\n" + "=" * 60)
        print("Agent Error")
        print("=" * 60)
        print(f"{e}")
        sys.exit(1)
    except Exception as e:
        save_log(agent, args.log_output)
        print("\n" + "=" * 60)
        print("Unexpected Error")
        print("=" * 60)
        print(f"An unexpected error occurred ({type(e).__name__}): {e}")
        if args.traceback:
            traceback.print_exc()
        else:
            print("Re-run with --traceback for the full stack trace.")
        sys.exit(1)
    
    save_log(agent, args.log_output)
    
    if result['success']:
        print("\n" + "=" * 60)
        print("Agent completed successfully!")
        print("=" * 60)
        print("\nNOTE: This was a DEMO run using simulated LLM responses.")
        print("For production use, configure API keys in .env and use main.py")
        sys.exit(0)
    
    print("\n" + "=" * 60)
    print("Agent encountered errors during execution")
    print("=" * 60)
    for failure in result['failures']:
        print(f"  - {failure['file']}: {failure['error']}")
    sys.exit(1)

if __name__ == "__main__":
    main()
