import pytest
from build_a_working_memory_module.contract import EvidenceStatus, PrivacyClass
from build_a_working_memory_module.policy import AccessContext, Budget, Policy
from build_a_working_memory_module.memory import (
    BudgetExceeded, ContradictionError, DuplicateKeyError, WorkingMemory,
)

def test_unauthorized_write_is_rejected_without_mutation(item_factory, memory, access):
    bad = AccessContext("viewer", access.owner_id, access.case_id)
    with pytest.raises(PermissionError):
        memory.put(item_factory(), 10, bad)
    assert memory.snapshot()["count"] == 0
    assert memory.write_count == 0

def test_wrong_owner_and_scope_are_rejected(item_factory, memory, access):
    with pytest.raises(PermissionError):
        memory.put(item_factory(), 10, AccessContext("case_agent", "other", "CASE-1"))
    with pytest.raises(PermissionError):
        memory.put(item_factory(scope="CASE-OTHER"), 10, access)
    assert memory.snapshot()["count"] == 0

def test_stale_item_rejected(item_factory, memory, access):
    with pytest.raises(ValueError, match="stale"):
        memory.put(item_factory(expires_at=10), 10, access)
    assert memory.snapshot()["count"] == 0

def test_duplicate_key_rejected(item_factory, memory, access):
    memory.put(item_factory(), 10, access)
    with pytest.raises(DuplicateKeyError):
        memory.put(item_factory(value="second"), 10, access)
    assert memory.snapshot()["count"] == 1

def test_private_item_rejected(item_factory, memory, access):
    private = item_factory(privacy=PrivacyClass.PRIVATE, value="sensitive")
    with pytest.raises(PermissionError, match="private"):
        memory.put(private, 10, access)
    assert "sensitive" not in str(memory.snapshot())

def test_capacity_budget_rejected_without_eviction(item_factory, memory, access):
    for i in range(3):
        memory.put(item_factory(key=f"k{i}"), 10, access)
    with pytest.raises(BudgetExceeded, match="capacity"):
        memory.put(item_factory(key="overflow"), 10, access)
    assert memory.snapshot()["count"] == 3
    assert "k0" in memory.active(10, access)

def test_item_character_budget(item_factory, memory, access):
    too_long = item_factory(value="x" * 1001)
    with pytest.raises(BudgetExceeded, match="character"):
        memory.put(too_long, 10, access)

def test_contradictory_verified_fact_rejected_and_existing_fact_preserved(item_factory, memory, access):
    first = item_factory(key="fact-a", value="in_transit", evidence_status=EvidenceStatus.VERIFIED,
                         evidence_id="independent-1", subject="order_status")
    second = item_factory(key="fact-b", value="delivered", evidence_status=EvidenceStatus.VERIFIED,
                          evidence_id="independent-2", subject="order_status")
    memory.put(first, 10, access)
    with pytest.raises(ContradictionError):
        memory.put(second, 10, access)
    active = memory.active(10, access)
    assert list(active) == ["fact-a"]
    assert active["fact-a"].value == "in_transit"

def test_expired_entries_removed_when_read(item_factory, memory, access):
    memory.put(item_factory(expires_at=12), 10, access)
    assert memory.active(12, access) == {}

def test_budget_configuration_rejects_negative_values():
    with pytest.raises(ValueError, match="max_steps"):
        Policy().validate_budget(Budget(max_steps=-1))

def test_runtime_budget_ledger_enforces_all_configured_limits():
    from build_a_working_memory_module.policy import BudgetLedger
    ledger = BudgetLedger(Budget(max_turns=1, max_steps=1, max_retries=1,
                                 max_plan_revisions=1, max_tool_calls=1,
                                 max_output_chars=4, max_simulated_seconds=0.5))
    ledger.consume_turn()
    ledger.consume_step()
    ledger.consume_retry()
    ledger.consume_plan_revision()
    ledger.consume_tool_call()
    ledger.consume_output("test")
    ledger.advance_time(0.5)
    with pytest.raises(RuntimeError, match="turns budget exceeded"):
        ledger.consume_turn()
    with pytest.raises(RuntimeError, match="output_chars budget exceeded"):
        ledger.consume_output("!")
    with pytest.raises(RuntimeError, match="simulated_seconds budget exceeded"):
        ledger.advance_time(0.01)
