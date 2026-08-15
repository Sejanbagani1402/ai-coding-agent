"""
Main agent orchestrator that coordinates the AI coding workflow.
"""

import json
from typing import Dict, Iterable, List, Optional
from src.repository import RepositoryExplorer, FileHandler
from src.llm import LLMClient
from src.llm.protocol import LLMClientProtocol
from src.utils import FileModifier
from src.utils.console import SEPARATOR, print_budget_options, print_section, print_separator
from src.config import Config


class AICodingAgent:
    """Main AI coding agent that orchestrates the workflow."""
    
    def __init__(self, repo_path: str, llm_client: Optional[LLMClientProtocol] = None):
        self.repo_path = repo_path
        self.explorer = RepositoryExplorer(repo_path)
        self.file_handler = FileHandler(repo_path)
        self.llm_client = llm_client or LLMClient()
        self.file_modifier = FileModifier(repo_path)
        self.execution_log = []
    
    def process_request(self, user_request: str) -> Dict:
        """Process a user request to modify the codebase."""
        print_section(f"Processing Request: {user_request}", leading_newline=True)
        print()
        
        # Step 1: Explore the repository
        print("Step 1: Exploring repository structure...")
        file_structure = self.explorer.get_file_structure()
        summary = self.explorer.get_summary()
        print(summary)
        self._log_step("Repository exploration", {"summary": summary})
        
        # Step 2: Identify relevant files
        print("\nStep 2: Identifying relevant files...")
        relevant_files = self._identify_relevant_files(file_structure)
        print(f"Found {len(relevant_files)} relevant files:")
        for file_path in relevant_files.keys():
            print(f"  - {file_path}")
        self._log_step("File identification", {"files": list(relevant_files.keys())})
        
        # Step 3: Analyze codebase and create execution plan
        print("\nStep 3: Analyzing codebase and creating execution plan...")
        try:
            analysis = self._analyze_codebase(summary, relevant_files, user_request, "Codebase analysis")
        except RuntimeError as e:
            error_msg = str(e)
            if "BUDGET_ERROR" in error_msg:
                return self._handle_budget_error(e, summary, relevant_files, user_request)
            else:
                print(f"\n[ERROR] {e}")
                raise
        
        # Step 4: Implement changes
        print("\nStep 4: Implementing changes...")
        changes_made = self._implement_changes(analysis)
        print(f"\nChanges made to {len(changes_made)} files:")
        for file_path in changes_made:
            print(f"  - {file_path}")
        self._log_step("Implementation", {"modified_files": changes_made})
        
        # Step 5: Generate summary
        print("\nStep 5: Generating summary...")
        summary_report = self._generate_summary(user_request, analysis, changes_made)
        print("\n" + summary_report)
        self._log_step("Summary generation", {"summary": summary_report})
        
        return {
            "success": True,
            "analysis": analysis,
            "changes_made": changes_made,
            "summary": summary_report,
            "execution_log": self.execution_log
        }
    
    def _identify_relevant_files(self, file_structure: Dict) -> Dict[str, str]:
        """Identify relevant files based on the repository structure."""
        # Prioritize common file types based on project structure
        relevant_files = self._read_files(
            file_info for file_info in file_structure['files']
            if file_info['extension'] in Config.PRIORITY_EXTENSIONS
        )
        
        # If no priority files found, get all readable files
        if not relevant_files:
            relevant_files = self._read_files(file_structure['files'][:20])  # Limit to first 20 files
        
        return relevant_files
    
    def _analyze_codebase(self, summary: str, relevant_files: Dict, user_request: str, log_step: str) -> Dict:
        """Ask the LLM for an execution plan, then report and log it."""
        analysis = self.llm_client.analyze_codebase(summary, relevant_files, user_request)
        print("\nAnalysis Results:")
        print(json.dumps(analysis, indent=2))
        self._log_step(log_step, analysis)
        return analysis
    
    def _read_files(self, file_infos: Iterable[Dict]) -> Dict[str, str]:
        """Read the readable, small enough files out of the given file entries."""
        contents = {}
        for file_info in file_infos:
            file_path = file_info['path']
            content = self.file_handler.read_file(file_path)
            if content and not self.file_handler.is_file_too_large(file_path):
                contents[file_path] = content
        return contents
    
    def _implement_changes(self, analysis: Dict) -> List[str]:
        """Implement the changes based on the analysis."""
        changes_made = []
        
        # Check if analysis contains files_to_modify
        if 'files_to_modify' not in analysis:
            print("No files to modify in analysis")
            return changes_made
        
        for file_info in analysis['files_to_modify']:
            file_path = file_info.get('file')
            change_description = file_info.get('changes', '')
            
            if not file_path:
                continue
            
            print(f"\nProcessing: {file_path}")
            print(f"Changes: {change_description}")
            
            # Read current content
            current_content = self.file_handler.read_file(file_path)
            if not current_content:
                print(f"  [WARN] Could not read file {file_path}")
                continue
            
            # Generate new content using LLM
            try:
                if self._apply_change(file_path, current_content, change_description):
                    changes_made.append(file_path)
                    print(f"  [OK] Successfully modified")
            except RuntimeError as e:
                if "BUDGET_ERROR" in str(e):
                    print(f"  [BUDGET_ERROR] Budget issue during implementation")
                    print(f"  Current tier: {self.llm_client.model_tier}")
                    # Try switching to lower tier for implementation
                    can_switch, new_tier, new_model = self.llm_client.switch_to_lower_tier()
                    if can_switch:
                        print(f"  Automatically switching to {new_tier} tier...")
                        try:
                            if self._apply_change(file_path, current_content, change_description):
                                changes_made.append(file_path)
                                print(f"  [OK] Successfully modified with {new_tier} tier")
                        except Exception as retry_error:
                            print(f"  [FAIL] Still failed with {new_tier} tier: {retry_error}")
                    else:
                        print(f"  [FAIL] No lower tiers available - stopping implementation")
                        print(f"  [INFO] Use demo mode to continue without API: python main_demo.py")
                        raise e
                else:
                    print(f"  [FAIL] Error: {e}")
            except Exception as e:
                print(f"  [FAIL] Error: {e}")
        
        return changes_made
    
    def _apply_change(self, file_path: str, current_content: str, change_description: str) -> bool:
        """Generate the new content for a file and write it, reporting write failures."""
        new_content = self.llm_client.generate_code_changes(
            file_path, 
            current_content, 
            change_description
        )
        
        if self.file_modifier.write_file(file_path, new_content):
            return True
        
        print(f"  [FAIL] Failed to write file")
        return False
    
    def _generate_summary(self, user_request: str, analysis: Dict, changes_made: List[str]) -> str:
        """Generate a summary of the changes made."""
        summary = f"{SEPARATOR}\n"
        summary += f"AI Coding Agent - Execution Summary\n"
        summary += f"{SEPARATOR}\n\n"
        
        summary += f"User Request: {user_request}\n\n"
        
        if 'understanding' in analysis:
            summary += f"Understanding: {analysis['understanding']}\n\n"
        
        if 'implementation_approach' in analysis:
            summary += f"Implementation Approach: {analysis['implementation_approach']}\n\n"
        
        summary += f"Files Modified: {len(changes_made)}\n"
        for file_path in changes_made:
            summary += f"  - {file_path}\n"
        
        summary += f"\nBackups created in: {self.file_modifier.backup_dir}\n"
        
        return summary
    
    def _log_step(self, step_name: str, data: Dict):
        """Log a step in the execution process."""
        self.execution_log.append({
            "step": step_name,
            "data": data
        })
    
    def _handle_budget_error(self, error: Exception, summary: str, relevant_files: Dict, user_request: str) -> Dict:
        """Handle budget errors by offering to switch to lower cost models."""
        print_section("Budget Error Detected", [
            f"{error}",
            "",
            f"Current model tier: {self.llm_client.model_tier}",
            f"Current model: {self.llm_client.model}"
        ], leading_newline=True)
        
        while True:
            can_switch, new_tier, new_model = self.llm_client.switch_to_lower_tier()
            
            if not can_switch:
                print_section("No lower cost tiers available", leading_newline=True)
                print_budget_options()
                raise RuntimeError("Budget exhausted and no lower tiers available")
            
            print_section(f"Lower cost tier available: {new_tier}", [f"Model: {new_model}"], leading_newline=True)
            print_separator()
            
            response = input("Do you want to switch to this lower cost tier? (y/n): ").lower().strip()
            
            if response == 'y' or response == 'yes':
                print(f"\nSwitching to {new_tier} tier with model {new_model}...")
                try:
                    return self._analyze_codebase(
                        summary, 
                        relevant_files, 
                        user_request, 
                        "Codebase analysis (with cost optimization)"
                    )
                except RuntimeError as e:
                    if "BUDGET_ERROR" in str(e):
                        print(f"\nStill encountering budget issues with {new_tier} tier...")
                        continue  # Try next lower tier
                    else:
                        raise
            else:
                print_section("User declined to switch tiers", leading_newline=True)
                print_budget_options()
                raise RuntimeError("Budget exhausted - user declined lower tier")
    
    def get_execution_log(self) -> List[Dict]:
        """Get the complete execution log."""
        return self.execution_log
    
    def save_execution_log(self, file_path: str):
        """Save the execution log to a file."""
        with open(file_path, 'w') as f:
            json.dump(self.execution_log, f, indent=2)
        print(f"Execution log saved to: {file_path}")
