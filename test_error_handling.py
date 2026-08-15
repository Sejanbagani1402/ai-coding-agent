"""Regression tests for error propagation.

Run with: python test_error_handling.py
"""

import json
import sys
import tempfile
import traceback
from pathlib import Path

from src.config import Config
from src.errors import (
    BackupError,
    BudgetExhaustedError,
    ConfigurationError,
    FileReadError,
    FileWriteError,
    LLMResponseError,
)
from src.llm.client import LLMClient
from src.repository import FileHandler
from src.utils import FileModifier
from src.agent import AICodingAgent


class StubProvider:
    """Provider stub that returns a canned response or raises a canned error."""

    def __init__(self, response=None, error=None):
        self.response = response
        self.error = error

    def generate_response(self, prompt, system_prompt, model, max_tokens, temperature):
        if self.error:
            raise self.error
        return self.response

    def validate_api_key(self):
        return True


def make_client(response=None, error=None, tier="medium"):
    """Build an LLMClient without touching provider SDKs or API keys."""
    client = LLMClient.__new__(LLMClient)
    client.provider = "anthropic"
    client.model_tier = tier
    client.model = Config.MODELS["anthropic"][tier]
    client.provider_client = StubProvider(response=response, error=error)
    return client


def expect_raises(exc_type, func, *args, **kwargs):
    try:
        func(*args, **kwargs)
    except exc_type as e:
        return e
    except Exception as e:
        raise AssertionError(f"Expected {exc_type.__name__}, got {type(e).__name__}: {e}")
    raise AssertionError(f"Expected {exc_type.__name__}, nothing was raised")


def test_malformed_json_is_not_swallowed():
    client = make_client(response="Sorry, I cannot help with that.")
    error = expect_raises(LLMResponseError, client.analyze_codebase, "summary", {}, "request")
    assert "JSON object" in str(error), error
    assert error.raw_response == "Sorry, I cannot help with that."

    client = make_client(response='{"understanding": "ok", "plan": [}')
    error = expect_raises(LLMResponseError, client.analyze_codebase, "summary", {}, "request")
    assert "malformed JSON" in str(error), error
    print("[OK] Unparseable analysis responses raise LLMResponseError")


def test_valid_json_still_parses():
    plan = {"understanding": "ok", "files_to_modify": []}
    client = make_client(response=f"Here is the plan:\n{json.dumps(plan)}\nThanks!")
    assert client.analyze_codebase("summary", {}, "request") == plan
    print("[OK] Valid analysis responses are parsed")


def test_empty_response_is_reported():
    client = make_client(response="   ")
    expect_raises(LLMResponseError, client.generate_response, "prompt")
    print("[OK] Empty provider responses raise LLMResponseError")


def test_provider_errors_are_classified_and_chained():
    client = make_client(error=Exception("Your credit balance is too low"))
    error = expect_raises(BudgetExhaustedError, client.generate_response, "prompt")
    assert "BUDGET_ERROR" in str(error), error
    assert error.__cause__ is not None, "provider error must be chained as __cause__"

    client = make_client(error=Exception("boom"))
    error = expect_raises(RuntimeError, client.generate_response, "prompt")
    assert "boom" in str(error), error
    assert error.__cause__ is not None, "provider error must be chained as __cause__"
    print("[OK] Provider errors are classified and keep their cause")


def test_unknown_tier_is_rejected():
    client = make_client()
    client.model_tier = "cheapest"
    expect_raises(ConfigurationError, client._get_model)
    print("[OK] Unknown model tiers raise ConfigurationError instead of silently using 'high'")


def test_file_handler_reports_failures():
    with tempfile.TemporaryDirectory() as tmp:
        handler = FileHandler(tmp)

        error = expect_raises(FileReadError, handler.read_file, "missing.py")
        assert "missing.py" in str(error), error
        assert handler.try_read_file("missing.py") is None

        Path(tmp, "binary.py").write_bytes(b"\xff\xfe\x00invalid")
        expect_raises(FileReadError, handler.read_file, "binary.py")

        Path(tmp, "sub").mkdir()
        expect_raises(FileWriteError, handler.write_file, "sub", "content")

        handler.write_file("nested/ok.py", "content")
        assert handler.read_file("nested/ok.py") == "content"
    print("[OK] FileHandler raises instead of returning None/False on failure")


def test_file_modifier_reports_failures():
    with tempfile.TemporaryDirectory() as tmp:
        modifier = FileModifier(tmp)

        Path(tmp, "dir").mkdir()
        expect_raises(BackupError, modifier.write_file, "dir", "content")
        expect_raises(FileWriteError, modifier.delete_file, "missing.py")

        Path(tmp, "plain.py").write_text("content")
        expect_raises(FileWriteError, modifier.write_file, "plain.py/child.py", "content")

        target = Path(tmp, "keep.py")
        target.write_text("original")
        modifier.write_file("keep.py", "updated")
        assert target.read_text() == "updated"
        assert modifier.list_backups() == ["keep.py"]

        modifier.restore_backup("keep.py")
        assert target.read_text() == "original"
    print("[OK] FileModifier raises instead of returning False on failure")


def test_failed_file_changes_are_propagated():
    with tempfile.TemporaryDirectory() as tmp:
        Path(tmp, "present.py").write_text("print('hi')\n")

        agent = AICodingAgent.__new__(AICodingAgent)
        agent.repo_path = tmp
        agent.file_handler = FileHandler(tmp)
        agent.file_modifier = FileModifier(tmp)
        agent.llm_client = make_client(response="print('bye')\n")
        agent.execution_log = []

        analysis = {
            "files_to_modify": [
                {"file": "present.py", "changes": "rewrite"},
                {"file": "absent.py", "changes": "rewrite"},
                {"changes": "no file key"},
            ]
        }

        changes_made, failures = agent._implement_changes(analysis)
        assert changes_made == ["present.py"], changes_made
        assert [f["file"] for f in failures] == ["absent.py", "<unknown>"], failures

        report = agent._generate_summary("request", analysis, changes_made, failures)
        assert "Files That Failed: 2" in report, report
    print("[OK] Per-file failures are reported instead of silently skipped")


def test_execution_log_write_errors_propagate():
    with tempfile.TemporaryDirectory() as tmp:
        agent = AICodingAgent.__new__(AICodingAgent)
        agent.execution_log = [{"step": "test", "data": {}}]
        expect_raises(FileWriteError, agent.save_execution_log, tmp)

        agent.execution_log = [{"step": "test", "data": {"value": object()}}]
        expect_raises(FileWriteError, agent.save_execution_log, str(Path(tmp, "log.json")))
    print("[OK] Execution log failures raise FileWriteError")


TESTS = [
    test_malformed_json_is_not_swallowed,
    test_valid_json_still_parses,
    test_empty_response_is_reported,
    test_provider_errors_are_classified_and_chained,
    test_unknown_tier_is_rejected,
    test_file_handler_reports_failures,
    test_file_modifier_reports_failures,
    test_failed_file_changes_are_propagated,
    test_execution_log_write_errors_propagate,
]


def main():
    print("AI Coding Agent - Error Handling Tests")
    print("=" * 60)

    failed = []
    for test in TESTS:
        try:
            test()
        except Exception as e:
            failed.append(test.__name__)
            print(f"[FAIL] {test.__name__}: {e}")
            traceback.print_exc()

    print("=" * 60)
    if failed:
        print(f"{len(failed)} test(s) failed: {', '.join(failed)}")
        return False

    print(f"All {len(TESTS)} error handling tests passed!")
    return True


if __name__ == "__main__":
    sys.exit(0 if main() else 1)
