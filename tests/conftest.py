import pytest
from build_a_working_memory_module.policy import AccessContext, Policy
from build_a_working_memory_module.memory import WorkingMemory
from build_a_working_memory_module.contract import MemoryItem, EvidenceStatus, PrivacyClass

@pytest.fixture
def access():
    return AccessContext("case_agent", "owner-1", "CASE-1")

@pytest.fixture
def policy():
    return Policy(max_items=3)

@pytest.fixture
def memory(policy):
    return WorkingMemory(3, policy, "owner-1", "CASE-1")

def make_item(key="k1", value="v1", now=10.0, **kwargs):
    data = dict(key=key, value=value, source="fixture:source", created_at=now,
                expires_at=now+10, scope="CASE-1",
                evidence_status=EvidenceStatus.PROPOSAL,
                privacy=PrivacyClass.INTERNAL)
    data.update(kwargs)
    return MemoryItem(**data)

@pytest.fixture
def item_factory():
    return make_item
