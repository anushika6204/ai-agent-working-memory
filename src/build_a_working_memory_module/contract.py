from dataclasses import dataclass
from enum import Enum
from typing import Any


class EvidenceStatus(str, Enum):
    PROPOSAL = "proposal"
    VERIFIED = "verified"


class PrivacyClass(str, Enum):
    PUBLIC = "public"
    INTERNAL = "internal"
    PRIVATE = "private"


class TerminalStatus(str, Enum):
    COMPLETED = "completed"
    UNRESOLVED = "unresolved"
    BLOCKED = "blocked"
    FAILED = "failed"
    TIMED_OUT = "timed_out"
    PARTIAL = "partial"


@dataclass(frozen=True, slots=True)
class MemoryItem:
    key: str
    value: str
    source: str
    created_at: float
    expires_at: float
    scope: str
    evidence_status: EvidenceStatus
    privacy: PrivacyClass = PrivacyClass.INTERNAL
    evidence_id: str | None = None
    subject: str | None = None

    def validate(self, now: float) -> None:
        required = {
            "key": self.key, "value": self.value, "source": self.source,
            "scope": self.scope,
        }
        for field, value in required.items():
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{field} is required")
        if not isinstance(self.created_at, (int, float)) or not isinstance(self.expires_at, (int, float)):
            raise ValueError("timestamps must be numeric")
        if self.created_at > now:
            raise ValueError("created_at cannot be in the future")
        if self.expires_at <= self.created_at or self.expires_at <= now:
            raise ValueError("memory item is stale or has invalid expiry")
        if not isinstance(self.evidence_status, EvidenceStatus):
            raise ValueError("invalid evidence_status")
        if not isinstance(self.privacy, PrivacyClass):
            raise ValueError("invalid privacy classification")
        if self.evidence_status is EvidenceStatus.VERIFIED:
            if not self.evidence_id or not self.evidence_id.strip():
                raise ValueError("verified evidence requires evidence_id")
            if self.source.startswith("generated:"):
                raise ValueError("generated content cannot be independent proof")
        if self.evidence_status is EvidenceStatus.PROPOSAL and self.evidence_id:
            raise ValueError("proposal cannot claim an independent evidence_id")
        if self.subject is not None and not self.subject.strip():
            raise ValueError("subject cannot be blank")

    def redacted(self) -> dict[str, Any]:
        return {
            "key": self.key,
            "value": "[REDACTED]",
            "source": self.source,
            "created_at": self.created_at,
            "expires_at": self.expires_at,
            "scope": self.scope,
            "evidence_status": self.evidence_status.value,
            "privacy": self.privacy.value,
            "evidence_id": self.evidence_id,
            "subject": self.subject,
        }
