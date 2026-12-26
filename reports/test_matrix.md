# Test matrix

| Assessment behavior | Test(s) | Expected evidence |
|---|---|---|
| Required fields / typed contract | `tests/contract/test_contract.py` | malformed input rejected |
| Independent evidence / no self-confirmation | contract tests | generated proposal cannot verify itself |
| Normal path and correlation ID | `test_normal_case_completes_with_correlation_and_bounded_memory` | completed structured result |
| Explicit unresolved path | `test_required_unknown_produces_explicit_unresolved_status` | unresolved terminal state |
| Authorization / owner / scope | boundary tests | rejected before mutation |
| Stale and expired data | stale and expiry tests | rejected or removed from active view |
| Duplicate / replay | duplicate and replay tests | no second write |
| Capacity / item-size budgets | capacity and character-budget tests | no eviction or over-budget write |
| Privacy | private rejection and snapshot redaction tests | private value absent from snapshot |
| Contradiction improvement | contradiction regression test | existing verified fact preserved |
| State integrity / recovery | recovery tests | invalid transition rejected; safe status classified |
| Runtime execution budgets | runtime ledger regression plus primary-flow counters | turns, steps, retries, plan revisions, tools, output characters, and simulated time are bounded |
| Pending questions | primary-flow memory assertion | pending question is a first-class expiring proposal item |
| Deterministic evidence IDs | repeated-run comparison | same flow produces the same ordered evidence IDs |

The suite uses deterministic fixtures and a fixed clock. There are no live provider tests because the assessment explicitly permits deterministic adapters and does not require credentials. Runtime budget counters are exercised in the core flow; retry and plan-revision counters are exposed and enforceable but remain zero in this deterministic no-retry demonstration.
