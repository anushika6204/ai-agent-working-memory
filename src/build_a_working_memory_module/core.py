import json
from dataclasses import asdict
from .contract import MemoryItem, EvidenceStatus, PrivacyClass, TerminalStatus
from .policy import AccessContext, Budget, Policy, BudgetLedger
from .memory import WorkingMemory
from .state import CaseState
from .evidence import EvidenceRecorder


def _item(key: str, value: str, source: str, now: float, case_id: str,
          status: EvidenceStatus, evidence_id: str | None = None,
          subject: str | None = None) -> MemoryItem:
    return MemoryItem(key, value, source, now, now + 60, case_id, status,
                      PrivacyClass.INTERNAL, evidence_id, subject)


def run_case(unresolved: bool = False, correlation_id: str = "case-demo-001") -> dict:
    now = 1000.0  # deterministic clock for reproducible tests and traces
    case_id, owner_id = "CASE-001", "owner-001"
    access = AccessContext("case_agent", owner_id, case_id)
    policy, budget = Policy(), Budget()
    policy.validate_budget(budget)
    ledger = BudgetLedger(budget)
    state = CaseState(correlation_id)
    recorder = EvidenceRecorder.create(correlation_id)
    memory = WorkingMemory(4, policy, owner_id, case_id)

    ledger.consume_step()
    state.transition("running", "case processing started", recorder.record("case_started"))
    recorder.record("budget_checked", {
        "max_turns": budget.max_turns, "max_steps": budget.max_steps,
        "max_tool_calls": budget.max_tool_calls,
        "max_output_chars": budget.max_output_chars,
        "max_simulated_seconds": budget.max_simulated_seconds,
    })

    ledger.consume_turn()
    ledger.consume_step()
    request_evidence = recorder.record("request_received")
    memory.put(_item("current_request", "Customer asks for delivery status.",
                     "intake", now, case_id, EvidenceStatus.PROPOSAL), now, access)

    ledger.consume_step()
    fact_evidence = recorder.record("fact_validated", {"evidence_id": "fixture-order-001"})
    memory.put(_item("validated_order", "Order ORD-100 is in transit.",
                     "fixture:order-service", now, case_id, EvidenceStatus.VERIFIED,
                     "fixture-order-001", "order_status"), now, access)

    ledger.consume_step()
    ledger.consume_tool_call()
    tool_evidence = recorder.record("tool_result_received", {"tool": "deterministic_status_adapter"})
    memory.put(_item("recent_tool_result", "Carrier scan received; parcel in transit.",
                     "deterministic_tool:tracking", now, case_id, EvidenceStatus.PROPOSAL), now, access)

    ledger.consume_step()
    pending_question = "Confirm delivery address if rerouting is requested."
    recorder.record("pending_question", {"question": pending_question})
    memory.put(_item("pending_question", pending_question, "agent:open_question", now,
                     case_id, EvidenceStatus.PROPOSAL), now, access)
    ledger.advance_time(0.25)

    status = TerminalStatus.UNRESOLVED if unresolved else TerminalStatus.COMPLETED
    ledger.consume_step()
    state.transition(status.value,
                     "required customer detail remains unknown" if unresolved else "case context assembled",
                     recorder.record("terminal_decision", {"status": status.value}))
    result = recorder.trace(state, memory, status.value)
    user_output = ("Your order is in transit." if not unresolved else
                   "I need confirmation of the delivery address before proceeding.")
    ledger.consume_output(user_output)
    result["metrics"] = {
        "memory_items": result["memory"]["count"],
        "memory_capacity": result["memory"]["capacity"],
        "writes": result["memory"]["write_count"],
        "rejections": result["memory"]["rejected_count"],
        **ledger.snapshot(),
        "external_cost": 0,
    }
    return result


def main() -> None:
    print(json.dumps({
        "normal": run_case(),
        "unresolved": run_case(unresolved=True, correlation_id="case-demo-002"),
    }, indent=2))


if __name__ == "__main__":
    main()
