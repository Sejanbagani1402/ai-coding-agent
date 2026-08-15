"""
Main agent orchestrator that coordinates the AI coding workflow.
"""

import json
from typing import Dict, List, Optional, Tuple
from src.repository import RepositoryExplorer, FileHandler
from src.llm import LLMClient
from src.utils import FileModifier
from src.config import Config
from src.errors import AgentError, BudgetExhaustedError, FileWriteError


class AICodingAgent:
    """Main AI coding agent that orchestrates the workflow."""
    
    def __init__(self, repo_path: str, llm_client: Optional[LLMClient] = None):
        self.repo_path = repo_path
        self.explorer = RepositoryExplorer(repo_path)
        self.file_handler = FileHandler(repo_path)
        # A caller supplied client (e.g. demo mode) skips provider/API key setup.
        self.llm_client = llm_client or LLMClient()
        self.file_modifier = FileModifier(repo_path)
        self.execution_log = []
    
    def process_request(self, user_request: str) -> Dict:
        """Process a user request to modify the codebase."""
        print(f"\n{'='*60}")
        print(f"Processing Request: {user_request}")
        print(f"{'='*60}\n")
        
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
            analysis = self.llm_client.analyze_codebase(
                summary, 
                relevant_files, 
                user_request
            )
            print("\nAnalysis Results:")
            print(json.dumps(analysis, indent=2))
            self._log_step("Codebase analysis", analysis)
        except BudgetExhaustedError as e:
            analysis = self._handle_budget_error(e, summary, relevant_files, user_request)
        
        # Step 4: Implement changes
        print("\nStep 4: Implementing changes...")
        changes_made, failures = self._implement_changes(analysis)
        print(f"\nChanges made to {len(changes_made)} files:")
        for file_path in changes_made:
            print(f"  - {file_path}")
        if failures:
            print(f"\nFailed to change {len(failures)} files:")
            for failure in failures:
                print(f"  - {failure['file']}: {failure['error']}")
        self._log_step(
            "Implementation",
            {"modified_files": changes_made, "failed_files": failures}
        )
        
        # Step 5: Generate summary
        print("\nStep 5: Generating summary...")
        summary_report = self._generate_summary(user_request, analysis, changes_made, failures)
        print("\n" + summary_report)
        self._log_step("Summary generation", {"summary": summary_report})
        
        return {
            "success": not failures,
            "analysis": analysis,
            "changes_made": changes_made,
            "failures": failures,
            "summary": summary_report,
            "execution_log": self.execution_log
        }
    
    def _identify_relevant_files(self, file_structure: Dict) -> Dict[str, str]:
        """Identify relevant files based on the repository structure."""
        relevant_files = {}
        
        # Prioritize common file types based on project structure
        for file_info in file_structure['files']:
            ext = file_info['extension']
            if ext in Config.PRIORITY_EXTENSIONS:
                file_path = file_info['path']
                if self.file_handler.is_file_too_large(file_path):
                    continue
                content = self.file_handler.try_read_file(file_path)
                if content is not None:
                    relevant_files[file_path] = content
        
        # If no priority files found, get all readable files
        if not relevant_files:
            for file_info in file_structure['files'][:20]:  # Limit to first 20 files
                file_path = file_info['path']
                if self.file_handler.is_file_too_large(file_path):
                    continue
                content = self.file_handler.try_read_file(file_path)
                if content is not None:
                    relevant_files[file_path] = content
        
        return relevant_files
    
    def _implement_changes(self, analysis: Dict) -> Tuple[List[str], List[Dict[str, str]]]:
        """Implement the changes based on the analysis.
        
        Returns the files that were modified and, for every file that could not
        be modified, the reason why. Budget exhaustion with no lower tier left
        aborts the whole step and propagates to the caller.
        """
        changes_made = []
        failures = []
        
        files_to_modify = analysis.get('files_to_modify')
        if not files_to_modify:
            print("No files to modify in analysis")
            return changes_made, failures
        
        for file_info in files_to_modify:
            file_path = file_info.get('file')
            change_description = file_info.get('changes', '')
            
            if not file_path:
                failures.append({
                    "file": "<unknown>",
                    "error": f"Analysis entry has no 'file' key: {file_info}"
                })
                continue
            
            print(f"\nProcessing: {file_path}")
            print(f"Changes: {change_description}")
            
            try:
                self._modify_file(file_path, change_description)
                changes_made.append(file_path)
                print(f"  [OK] Successfully modified")
            except BudgetExhaustedError as e:
                retried = self._retry_with_lower_tier(file_path, change_description, e)
                if retried:
                    changes_made.append(file_path)
                else:
                    failures.append({"file": file_path, "error": str(e)})
            except AgentError as e:
                print(f"  [FAIL] {e}")
                failures.append({"file": file_path, "error": str(e)})
        
        return changes_made, failures
    
    def _modify_file(self, file_path: str, change_description: str):
        """Generate and write the new content for a single file."""
        current_content = self.file_handler.read_file(file_path)
        
        new_content = self.llm_client.generate_code_changes(
            file_path, 
            current_content, 
            change_description
        )
        
        self.file_modifier.write_file(file_path, new_content)
    
    def _retry_with_lower_tier(
        self, 
        file_path: str, 
        change_description: str, 
        error: BudgetExhaustedError
    ) -> bool:
        """Retry a single file on a lower cost tier after a budget error."""
        print(f"  [BUDGET_ERROR] Budget issue during implementation")
        print(f"  Current tier: {self.llm_client.model_tier}")
        
        can_switch, new_tier, _new_model = self.llm_client.switch_to_lower_tier()
        if not can_switch:
            print(f"  [FAIL] No lower tiers available - stopping implementation")
            print(f"  [INFO] Use demo mode to continue without API: python main_demo.py")
            raise error
        
        print(f"  Automatically switching to {new_tier} tier...")
        try:
            self._modify_file(file_path, change_description)
        except AgentError as retry_error:
            print(f"  [FAIL] Still failed with {new_tier} tier: {retry_error}")
            return False
        
        print(f"  [OK] Successfully modified with {new_tier} tier")
        return True
    
    def _generate_summary(
        self, 
        user_request: str, 
        analysis: Dict, 
        changes_made: List[str],
        failures: List[Dict[str, str]] = None
    ) -> str:
        """Generate a summary of the changes made."""
        summary = f"{'='*60}\n"
        summary += f"AI Coding Agent - Execution Summary\n"
        summary += f"{'='*60}\n\n"
        
        summary += f"User Request: {user_request}\n\n"
        
        if 'understanding' in analysis:
            summary += f"Understanding: {analysis['understanding']}\n\n"
        
        if 'implementation_approach' in analysis:
            summary += f"Implementation Approach: {analysis['implementation_approach']}\n\n"
        
        summary += f"Files Modified: {len(changes_made)}\n"
        for file_path in changes_made:
            summary += f"  - {file_path}\n"
        
        if failures:
            summary += f"\nFiles That Failed: {len(failures)}\n"
            for failure in failures:
                summary += f"  - {failure['file']}: {failure['error']}\n"
        
        summary += f"\nBackups created in: {self.file_modifier.backup_dir}\n"
        
        return summary
    
    def _log_step(self, step_name: str, data: Dict):
        """Log a step in the execution process."""
        self.execution_log.append({
            "step": step_name,
            "data": data
        })
    
    def _handle_budget_error(
        self, 
        error: BudgetExhaustedError, 
        summary: str, 
        relevant_files: Dict, 
        user_request: str
    ) -> Dict:
        """Handle budget errors by offering to switch to lower cost models."""
        print(f"\n{'='*60}")
        print("Budget Error Detected")
        print(f"{'='*60}")
        print(f"{error}")
        print(f"\nCurrent model tier: {self.llm_client.model_tier}")
        print(f"Current model: {self.llm_client.model}")
        
        while True:
            can_switch, new_tier, new_model = self.llm_client.switch_to_lower_tier()
            
            if not can_switch:
                self._print_budget_options()
                raise BudgetExhaustedError(
                    "Budget exhausted and no lower tiers available",
                    tier=self.llm_client.model_tier,
                ) from error
            
            print(f"\n{'='*60}")
            print(f"Lower cost tier available: {new_tier}")
            print(f"Model: {new_model}")
            print(f"{'='*60}")
            
            try:
                response = input("Do you want to switch to this lower cost tier? (y/n): ").lower().strip()
            except EOFError as e:
                # No interactive terminal: do not silently pick a tier for the user.
                self._print_budget_options()
                raise BudgetExhaustedError(
                    "Budget exhausted and no terminal available to confirm a lower tier",
                    tier=self.llm_client.model_tier,
                ) from e
            
            if response in ('y', 'yes'):
                print(f"\nSwitching to {new_tier} tier with model {new_model}...")
                try:
                    analysis = self.llm_client.analyze_codebase(summary, relevant_files, user_request)
                except BudgetExhaustedError:
                    print(f"\nStill encountering budget issues with {new_tier} tier...")
                    continue  # Try next lower tier
                
                print("\nAnalysis Results:")
                print(json.dumps(analysis, indent=2))
                self._log_step("Codebase analysis (with cost optimization)", analysis)
                return analysis
            else:
                print("\n" + "="*60)
                print("User declined to switch tiers")
                print("="*60)
                self._print_budget_options()
                raise BudgetExhaustedError(
                    "Budget exhausted - user declined lower tier",
                    tier=self.llm_client.model_tier,
                ) from error
    
    @staticmethod
    def _print_budget_options():
        """Print the options available when the budget is exhausted."""
        print("\n" + "="*60)
        print("Cannot continue within the current budget")
        print("="*60)
        print("Options:")
        print("1. Add credits to your LLM provider account")
        print("2. Use demo mode (no API required):")
        print("   python main_demo.py <repo_path> \"<user_request>\"")
    
    def get_execution_log(self) -> List[Dict]:
        """Get the complete execution log."""
        return self.execution_log
    
    def save_execution_log(self, file_path: str):
        """Save the execution log to a file.
        
        Raises:
            FileWriteError: if the log could not be serialized or written.
        """
        try:
            with open(file_path, 'w') as f:
                json.dump(self.execution_log, f, indent=2)
        except OSError as e:
            raise FileWriteError(f"Could not write execution log: {e}", file_path) from e
        except TypeError as e:
            raise FileWriteError(f"Execution log is not JSON serializable: {e}", file_path) from e
        
        print(f"Execution log saved to: {file_path}")
