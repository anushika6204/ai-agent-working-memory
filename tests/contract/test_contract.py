import pytest
from build_a_working_memory_module.contract import EvidenceStatus
from build_a_working_memory_module.policy import AccessContext

def test_required_fields_rejected(item_factory, memory, access):
    item = item_factory(key="")
    with pytest.raises(ValueError, match="key is required"):
        memory.put(item, 10, access)

def test_verified_requires_independent_evidence(item_factory, memory, access):
    item = item_factory(evidence_status=EvidenceStatus.VERIFIED, source="generated:model")
    with pytest.raises(ValueError, match="evidence_id"):
        memory.put(item, 10, access)

def test_generated_content_cannot_be_verified(item_factory, memory, access):
    item = item_factory(evidence_status=EvidenceStatus.VERIFIED,
                        evidence_id="self-proof", source="generated:model")
    with pytest.raises(ValueError, match="independent proof"):
        memory.put(item, 10, access)

def test_future_timestamp_rejected(item_factory, memory, access):
    item = item_factory(created_at=11, expires_at=20)
    with pytest.raises(ValueError, match="future"):
        memory.put(item, 10, access)
