from dataclasses import dataclass, asdict
from .memory import WorkingMemory
from .state import CaseState


@dataclass
class EvidenceRecorder:
    correlation_id: str
    records: list[dict]
    sequence: int = 0

    @classmethod
    def create(cls, correlation_id: str) -> "EvidenceRecorder":
        return cls(correlation_id, [])

    def record(self, event: str, detail: dict | None = None) -> str:
        self.sequence += 1
        evidence_id = f"ev-{self.sequence:010d}"
        self.records.append({
            "evidence_id": evidence_id,
            "correlation_id": self.correlation_id,
            "event": event,
            "detail": detail or {},
        })
        return evidence_id

    def trace(self, state: CaseState, memory: WorkingMemory, status: str) -> dict:
        return {
            "correlation_id": self.correlation_id,
            "status": status,
            "state_transitions": state.transitions,
            "events": self.records,
            "memory": memory.snapshot(),
        }
