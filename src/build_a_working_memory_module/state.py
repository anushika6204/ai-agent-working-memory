from dataclasses import dataclass, field
from .contract import TerminalStatus


_ALLOWED = {
    "created": {"running", "blocked", "failed"},
    "running": {"completed", "unresolved", "blocked", "failed", "timed_out", "partial"},
}


@dataclass
class CaseState:
    correlation_id: str
    status: str = "created"
    transitions: list[dict] = field(default_factory=list)

    def transition(self, new_status: str, reason: str, evidence_id: str | None = None) -> None:
        if new_status not in _ALLOWED.get(self.status, set()):
            raise ValueError(f"invalid state transition: {self.status} -> {new_status}")
        self.transitions.append({
            "from": self.status, "to": new_status, "reason": reason,
            "evidence_id": evidence_id,
        })
        self.status = new_status

    @property
    def terminal_status(self) -> TerminalStatus | None:
        try:
            return TerminalStatus(self.status)
        except ValueError:
            return None
