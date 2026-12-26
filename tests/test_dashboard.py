import json
from dashboard_helpers import load_policy,load_test_matrix,run_demo

def test_dashboard_normal_case():
    result=run_demo(False,"ui-normal-001")
    assert result["status"]=="completed"
    assert result["memory"]["count"]==4
    assert len(result["events"])>=5

def test_dashboard_unresolved_case():
    result=run_demo(True,"ui-unresolved-001")
    assert result["status"]=="unresolved"
    assert result["correlation_id"]=="ui-unresolved-001"

def test_dashboard_rejects_blank_correlation_id():
    try: run_demo(False," ")
    except ValueError as exc: assert "Correlation ID" in str(exc)
    else: raise AssertionError("blank correlation ID should be rejected")

def test_policy_and_matrix_are_readable(tmp_path):
    p=tmp_path/"policy.json"
    p.write_text(json.dumps({"authorized_role":"case_agent","max_items":5,"max_item_chars":1000,"allow_private":False,"budgets":{"max_steps":10}}),encoding="utf-8")
    assert load_policy(p)["max_items"]==5
    m=tmp_path/"matrix.md"; m.write_text("# Test matrix",encoding="utf-8")
    assert load_test_matrix(m)=="# Test matrix"
