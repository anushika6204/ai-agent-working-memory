from dataclasses import dataclass
from .contract import TerminalStatus


@dataclass(frozen=True)
class RecoveryDecision:
    status: TerminalStatus
    owner: str
    next_action: str


def classify_failure(error: Exception) -> RecoveryDecision:
    if isinstance(error, PermissionError):
        return RecoveryDecision(TerminalStatus.BLOCKED, "policy", "Correct authorization or case scope; do not bypass policy.")
    if isinstance(error, TimeoutError):
        return RecoveryDecision(TerminalStatus.TIMED_OUT, "orchestrator", "Stop this attempt; retry only as a new bounded operation.")
    if isinstance(error, (ValueError, RuntimeError)):
        return RecoveryDecision(TerminalStatus.FAILED, "application", "Inspect the redacted trace, correct the input or budget, then retry.")
    return RecoveryDecision(TerminalStatus.FAILED, "operator", "Review the failure before any retry.")
