from pathlib import Path
import json
from build_a_working_memory_module import run_case

def load_policy(path):
    data=json.loads(Path(path).read_text(encoding="utf-8"))
    required={"authorized_role","max_items","max_item_chars","allow_private","budgets"}
    missing=required.difference(data)
    if missing: raise ValueError("Policy is missing required fields: "+", ".join(sorted(missing)))
    return data

def load_test_matrix(path):
    return Path(path).read_text(encoding="utf-8")

def run_demo(unresolved=False,correlation_id="studio-case-001"):
    if not isinstance(correlation_id,str) or not correlation_id.strip() or len(correlation_id)>80:
        raise ValueError("Correlation ID must contain 1 to 80 non-whitespace characters.")
    return run_case(unresolved=unresolved,correlation_id=correlation_id.strip())
