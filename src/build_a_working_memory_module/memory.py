from collections import OrderedDict
from .contract import EvidenceStatus, MemoryItem, PrivacyClass
from .policy import AccessContext, Policy


class DuplicateKeyError(ValueError):
    pass


class ContradictionError(ValueError):
    pass


class BudgetExceeded(RuntimeError):
    pass


class WorkingMemory:
    def __init__(self, capacity: int, policy: Policy, owner_id: str, case_id: str):
        if capacity < 1:
            raise ValueError("capacity must be at least one")
        self.capacity = min(capacity, policy.max_items)
        self.policy = policy
        self.owner_id = owner_id
        self.case_id = case_id
        self._items: OrderedDict[str, MemoryItem] = OrderedDict()
        self.write_count = 0
        self.rejected_count = 0

    def put(self, item: MemoryItem, now: float, access: AccessContext) -> None:
        # Trust boundary: all checks happen before state mutation.
        try:
            self.policy.authorize(access, self.owner_id, self.case_id)
            item.validate(now)
            if item.scope != self.case_id:
                raise PermissionError("item scope does not match this case")
            if item.privacy is PrivacyClass.PRIVATE and not self.policy.allow_private:
                raise PermissionError("private data is not allowed in working memory")
            if len(item.value) > self.policy.max_item_chars:
                raise BudgetExceeded("item exceeds character budget")
            if item.key in self._items:
                raise DuplicateKeyError("duplicate key rejected")
            if item.evidence_status is EvidenceStatus.VERIFIED and item.subject:
                for existing in self._items.values():
                    if (existing.evidence_status is EvidenceStatus.VERIFIED
                        and existing.subject == item.subject and existing.value != item.value):
                        raise ContradictionError("conflicting verified fact rejected")
            if len(self._items) >= self.capacity:
                raise BudgetExceeded("working-memory capacity reached")
        except Exception:
            self.rejected_count += 1
            raise
        self._items[item.key] = item
        self.write_count += 1

    def active(self, now: float, access: AccessContext) -> dict[str, MemoryItem]:
        self.policy.authorize(access, self.owner_id, self.case_id)
        expired = [key for key, item in self._items.items() if item.expires_at <= now]
        for key in expired:
            del self._items[key]
        return {
            key: item for key, item in self._items.items()
            if item.scope == access.case_id and item.privacy is not PrivacyClass.PRIVATE
        }

    def snapshot(self) -> dict:
        return {
            "capacity": self.capacity,
            "count": len(self._items),
            "items": [item.redacted() for item in self._items.values()],
            "write_count": self.write_count,
            "rejected_count": self.rejected_count,
        }
