import pytest
from build_a_working_memory_module.contract import TerminalStatus
from build_a_working_memory_module.recovery import classify_failure
from build_a_working_memory_module.state import CaseState

def test_recovery_classifies_authorization_as_blocked():
    decision = classify_failure(PermissionError("denied"))
    assert decision.status is TerminalStatus.BLOCKED
    assert decision.owner == "policy"

def test_recovery_classifies_timeout():
    decision = classify_failure(TimeoutError("late"))
    assert decision.status is TerminalStatus.TIMED_OUT

def test_state_rejects_invalid_transition():
    state = CaseState("c1")
    with pytest.raises(ValueError, match="invalid state transition"):
        state.transition("completed", "cannot skip running")

def test_replay_duplicate_is_rejected(item_factory, memory, access):
    item = item_factory(key="replayed-operation")
    memory.put(item, 10, access)
    with pytest.raises(ValueError, match="duplicate"):
        memory.put(item, 10, access)
    assert memory.snapshot()["count"] == 1
