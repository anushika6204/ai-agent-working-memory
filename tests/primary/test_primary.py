from build_a_working_memory_module.core import run_case
from build_a_working_memory_module.contract import TerminalStatus

def test_normal_case_completes_with_correlation_and_bounded_memory():
    result = run_case()
    assert result["status"] == TerminalStatus.COMPLETED.value
    assert result["correlation_id"] == "case-demo-001"
    assert result["memory"]["count"] <= result["memory"]["capacity"]
    assert result["metrics"]["tool_calls"] <= 2
    assert result["events"]

def test_required_unknown_produces_explicit_unresolved_status():
    result = run_case(unresolved=True)
    assert result["status"] == TerminalStatus.UNRESOLVED.value
    assert result["state_transitions"][-1]["to"] == "unresolved"

def test_snapshot_redacts_values():
    result = run_case()
    assert all(x["value"] == "[REDACTED]" for x in result["memory"]["items"])

def test_pending_question_is_first_class_bounded_memory_item():
    result = run_case(unresolved=True)
    items = {item["key"]: item for item in result["memory"]["items"]}
    assert "pending_question" in items
    assert items["pending_question"]["evidence_status"] == "proposal"
    assert result["memory"]["count"] <= result["memory"]["capacity"]


def test_evidence_ids_are_deterministic_for_same_execution():
    first = run_case()
    second = run_case()
    assert [event["evidence_id"] for event in first["events"]] == [
        event["evidence_id"] for event in second["events"]
    ]
