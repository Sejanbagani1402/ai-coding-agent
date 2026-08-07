import json
from typing import Dict, Optional

class DemoLLMClient:
    """Mock LLM client that provides predefined responses for demonstration."""
    
    def __init__(self):
        self.provider = "demo"
        self.model = "demo-model"
    
    def generate_response(self, prompt: str, system_prompt: Optional[str] = None) -> str:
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