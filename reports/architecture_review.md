# Conceptual architecture note

## Components and boundaries

- `contract.py`: immutable typed memory record, evidence status, privacy class, terminal status, and validation.
- `policy.py`: caller role/owner/case authorization, resource limits, and a runtime `BudgetLedger` that rejects over-budget consumption.
- `memory.py`: bounded ordered store and the write/read trust boundary.
- `state.py`: legal lifecycle transitions.
- `core.py`: deterministic case-agent flow.
- `evidence.py`: correlation-linked event records with deterministic per-trace sequence IDs and redacted snapshots.
- `recovery.py`: failure classification and safe next action.

## State transitions

`created -> running -> completed | unresolved | blocked | failed | timed_out | partial`

A terminal state cannot transition again. `UNRESOLVED` means processing safely reached a point where required information is missing; it is not equivalent to failure or completion.

## Assumptions and trade-offs

The trusted caller supplies owner, case, source, and evidence metadata. In-memory storage avoids persistence of short-lived context but loses state on restart. Conservative privacy rejection reduces leakage risk but means private data must be handled by a separate approved system. Capacity rejection is chosen over silent eviction so a caller cannot unknowingly lose a still-relevant item. Pending questions are explicit proposal items in the same bounded store. Runtime counters enforce turns, steps, retries, plan revisions, tool calls, output characters, and simulated time; unused retry and plan-revision allowances remain zero in the deterministic happy-path flow. Evidence IDs are deterministic within a trace and are not globally unique identifiers. Exact contradiction matching is deterministic and explainable but will not detect semantic conflicts.

## Residual risks

Metadata is not cryptographically authenticated; authorization is local policy rather than identity-provider-backed; the module is single-process and not thread-safe; redaction is applied to memory snapshots but callers must also avoid putting secrets in event details. No external tool is invoked after rejection. Operational deployment would need authenticated identity, concurrency controls, secure persistence if required, and audited evidence verification—but these are outside this assessment's synthetic scope.
