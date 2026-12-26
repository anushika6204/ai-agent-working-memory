# Build a Working Memory Module

A deterministic Python 3.11+ implementation of short-lived, bounded working memory for a single case-agent session. It stores the current request, validated facts, recent tool results, and pending questions. **Memory is not truth**: entries are provenance-bearing, scoped, expiring context—not authoritative facts.

## Scope

Implemented only for the supplied assessment scenario. No live model, tool provider, network call, database, credentials, production data, or consequential action is used. The application flow is deterministic and uses synthetic fixtures.

## Requirements and setup

- Python 3.11+
- Git (optional)
- pytest

From this directory:

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate
python -m pip install -e ".[dev]"
```

Run the normal demonstration:

```bash
python -m build_a_working_memory_module
```

Run all tests:

```bash
pytest
```

Run a focused suite:

```bash
pytest tests/contract tests/primary tests/boundary tests/recovery
```

No environment variables or API keys are required.

## Expected demonstration

The command prints one JSON record with a `correlation_id`, terminal `status`, active memory count, and redacted memory snapshot. The normal synthetic case completes. A separate explicit unresolved example demonstrates a safe terminal outcome when a required question remains unanswered. Example records are saved in `traces/`.

## Architecture

```text
Caller
  |
  v
core.run_case (application flow)
  |-- Policy: role, owner, case scope, budgets
  |-- Contract: typed item, provenance, status, validation
  |-- WorkingMemory: bounded insertion, expiry, privacy, contradiction guard
  |-- State: explicit terminal status and transition history
  |-- Evidence: correlation/evidence IDs, redacted snapshots, metrics
  |-- Recovery: deterministic safe outcomes
  v
Structured result + trace
```

### Trust boundary

`WorkingMemory.put()` is the named write trust boundary. It validates the item, authorization context, scope, privacy classification, time/expiry, duplicate key, contradiction rule, and capacity before changing state. `WorkingMemory.active()` re-checks expiry and returns only active, permitted items. Application policy is enforced in code; prompts are not an authorization mechanism.

### Core invariants

1. **Boundedness:** active stored entries never exceed configured capacity; each operation is within explicit turn, step, tool-call, output, and simulated-time budgets.
2. **Freshness:** every item has a source, timestamp, case scope, and expiry; `expires_at` must be later than both `created_at` and the operation time.
3. **Provenance / non-self-confirmation:** generated content is `PROPOSAL`; only separately supplied `VERIFIED` evidence can be treated as validated fact. A proposal cannot verify itself.
4. **Authorization:** writes require the authorized `case_agent` role, matching owner, and matching case scope.
5. **Privacy:** `PRIVATE` entries are rejected from this working-memory store; traces redact values and do not serialize private content.
6. **Integrity:** rejected writes do not mutate state; duplicate keys are rejected; conflicting verified facts for the same subject are not silently overwritten.
7. **Explicit outcomes:** completed, unresolved, blocked, failed, timed-out, and partial are distinct terminal statuses.

### Proposal versus verified evidence

`MemoryItem` carries an `evidence_status`. A proposal is model/generated content and is not proof. A verified item must identify an evidence ID and an independent source; generated content cannot cite itself as independent evidence. The application only labels supplied fixture facts as verified after deterministic validation.

### Failure and recovery

- Authorization, validation, stale data, duplicate keys, privacy, contradictions, and budgets are rejected before mutation.
- A required unanswered question yields `UNRESOLVED`, not a fabricated answer.
- A timeout yields `TIMED_OUT`; the caller can retry only through a new bounded operation/correlation ID.
- Unexpected application errors become `FAILED` with a redacted reason; no automatic tool side effect is attempted.
- `recovery.py` provides explicit classification and safe next-action guidance.

## Concept map: failures and controls

| Failure mode | Control | Evidence |
|---|---|---|
| Unauthorized caller or wrong case | role/owner/scope check at `put` | `test_unauthorized_write_is_rejected_without_mutation` |
| Malformed or incomplete item | contract validation | contract negative tests |
| Expired/stale item | creation/expiry and active-time checks | stale boundary test |
| Duplicate key / replay | duplicate rejection; stable operation IDs in trace | duplicate and replay tests |
| Capacity or execution budget exceeded | bounded store and `Budget` | capacity and budget tests |
| Private content leakage | private-item rejection and value redaction | privacy test and trace inspection |
| Confident contradiction | verified-fact contradiction guard | architecture regression test |
| Missing required answer | explicit unresolved outcome | unresolved flow test |

## Critical design review

A tempting but unsafe design is a plain dictionary that accepts arbitrary strings and silently overwrites matching keys. It is small, but it loses provenance, makes stale/private content indistinguishable, permits cross-case contamination, and lets a confident proposal replace a verified fact.

The implemented improvement is a **verified-fact contradiction guard**: when a new verified item targets an existing verified subject with a different value, the write is rejected with `ContradictionError`; the existing state remains unchanged. This intentionally favors safety over automatic reconciliation. A human or upstream adjudication process must resolve the conflict outside this module. A regression test proves the guard and non-mutation.

## Measurements and evidence

- `reports/test_matrix.md`: behavior-to-test mapping.
- `reports/measurements.json`: deterministic operation counts and capacity/budget observations.
- `reports/defect_record.md`: intentionally failing fixture, reproduction, expected/actual behavior, fix, and regression test.
- `traces/normal_path.json`, `traces/unresolved_path.json`: redacted structured traces with correlation IDs, state transitions, evidence IDs, and terminal statuses.
- `traces/state_snapshot.json`: redacted state snapshot.
- `reports/test_output.txt`: captured passing test output from this project build.

Measurements use deterministic counters and a simulated clock; they are not claims about production latency or provider cost. No provider is configured, so external cost is zero by design, not a performance benchmark.

## Limits and residual risk

- In-memory only; process restart loses state.
- Single-case, single-process model; no concurrent/distributed locking.
- No cryptographic provenance verification; evidence IDs and source labels are contract metadata supplied by the trusted caller.
- No semantic retrieval, model reasoning, external authorization service, or live tool integration.
- Contradiction detection is exact subject/value comparison, not semantic entailment.
- Simulated execution time is deterministic and does not measure wall-clock latency.
- Privacy policy is intentionally conservative: private items are rejected rather than encrypted or persisted elsewhere.

## Walkthrough

1. `contract.py` defines typed data and validation.
2. `policy.py` defines caller authorization and resource budgets.
3. `core.py` creates a case-scoped memory, inserts the request and validated synthetic facts, records a tool result and pending question, then returns an explicit status.
4. `state.py` validates terminal state transitions.
5. `evidence.py` creates redacted trace and measurement records.
6. `recovery.py` maps failures to a safe terminal status and next action.
7. `tests/` proves normal behavior and negative boundaries; `traces/` and `reports/` provide reviewable evidence.

## Recovery

Do not infer missing facts from memory. For `UNRESOLVED`, request the missing information. For `BLOCKED`, correct authorization or policy configuration. For `TIMED_OUT`, stop the current operation and start a new bounded attempt if authorized. For `FAILED`, inspect the redacted trace and correct the cause before retrying. Never bypass the write boundary.


## Interactive web interface

A Streamlit dashboard is available in app.py with tabs for system overview, deterministic case execution, redacted memory inspection, policy and budget viewing, evidence and trace inspection/download, and requirement-to-test coverage. Run locally with:

    python -m pip install -r requirements.txt
    python -m pip install -e .
    streamlit run app.py

The dashboard calls the same deterministic run_case() implementation as the CLI. It does not add persistence, multi-user isolation, live model integrations, or external tool providers. Memory and run history are session-local and are lost when the process/session restarts.
