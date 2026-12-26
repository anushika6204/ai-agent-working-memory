from __future__ import annotations
import json
from pathlib import Path
import streamlit as st
from dashboard_helpers import load_policy, load_test_matrix, run_demo
from build_a_working_memory_module.recovery import classify_failure

ROOT=Path(__file__).resolve().parent
st.set_page_config(page_title="Working Memory Studio",page_icon="🧠",layout="wide")
st.markdown("""<style>.block-container{padding-top:2rem;max-width:1440px}[data-testid="stMetric"]{background:rgba(120,120,140,.08);border:1px solid rgba(120,120,140,.18);padding:14px 16px;border-radius:14px}.hero{padding:1.4rem 1.6rem;border:1px solid rgba(120,120,140,.25);border-radius:18px;background:linear-gradient(120deg,rgba(75,105,180,.12),rgba(40,160,150,.07))}.muted{color:#8b93a5;font-size:.92rem}</style>""",unsafe_allow_html=True)
if "last_result" not in st.session_state: st.session_state.last_result=None
if "run_history" not in st.session_state: st.session_state.run_history=[]
st.sidebar.markdown("## 🧠 Working Memory Studio")
st.sidebar.caption("Deterministic · Bounded · Privacy-aware")
st.sidebar.success("Demo mode · Synthetic fixtures")
st.sidebar.caption("No model provider, database, external tools, or production data is connected.")
st.sidebar.markdown("[GitHub repository](https://github.com/anushika6204/ai-agent-working-memory)")
st.markdown('<div class="hero"><h1>Working Memory Studio</h1><p class="muted">Explore case execution, scoped memory, policy boundaries, evidence trails, and test coverage.</p></div>',unsafe_allow_html=True)
policy=load_policy(ROOT/"policies"/"default.json")
matrix=load_test_matrix(ROOT/"reports"/"test_matrix.md")
latest=st.session_state.last_result
overview,runner,memory_tab,policy_tab,evidence,quality=st.tabs(["⌂ Overview","▶ Run a case","◫ Memory explorer","⚙ Policy & budgets","⌁ Evidence & traces","✓ Quality & tests"])
with overview:
 st.subheader("System overview")
 a,b,c,d=st.columns(4)
 a.metric("Memory capacity",policy["max_items"],"items per case")
 b.metric("Item character limit",policy["max_item_chars"],"characters")
 c.metric("Private memory","Blocked" if not policy["allow_private"] else "Allowed")
 d.metric("Test groups",4,"contract · primary · boundary · recovery")
 x,y=st.columns(2)
 x.markdown("**Core guarantees**\n- Role, owner, and case-scope authorization\n- Expiring, provenance-bearing entries\n- Proposals cannot self-verify\n- Duplicate and contradiction rejection")
 y.markdown("**Operational safeguards**\n- Private data rejected; snapshots redacted\n- Bounded memory and execution budgets\n- Explicit terminal outcomes\n- Deterministic evidence IDs and traces")
 st.info("This interface runs the repository's deterministic assessment implementation. It is not a live AI agent or persistent multi-user memory service.")
 if latest: st.metric("Latest execution",latest["status"].upper())
with runner:
 st.subheader("Execute a deterministic case")
 st.write("Runs the real run_case() flow using its synthetic order-tracking fixture.")
 with st.form("run_case_form"):
  cid=st.text_input("Correlation ID",value="studio-case-001",max_chars=80)
  scenario=st.radio("Scenario",["Normal completion","Required detail unresolved"],horizontal=True)
  submit=st.form_submit_button("Run case",type="primary",use_container_width=True)
 if submit:
  try:
   result=run_demo(scenario=="Required detail unresolved",cid.strip())
   st.session_state.last_result=result
   st.session_state.run_history.insert(0,result)
   st.success("Execution finished: "+result["status"].upper())
  except Exception as exc:
   decision=classify_failure(exc)
   st.error(decision.status.value.upper()+": "+str(exc))
   st.warning("Recovery owner: "+decision.owner+". "+decision.next_action)
 if st.session_state.last_result:
  result=st.session_state.last_result
  a,b,c=st.columns(3)
  a.metric("Terminal status",result["status"].upper())
  b.metric("Active memory items",result["memory"]["count"])
  c.metric("Evidence events",len(result["events"]))
  st.success("Your order is in transit." if result["status"]=="completed" else "I need confirmation of the delivery address before proceeding.")
  with st.expander("Full structured execution result"): st.json(result)
with memory_tab:
 st.subheader("Memory explorer")
 st.caption("Values are redacted by the module before they reach this interface.")
 if not latest: st.info("Run a case to inspect its memory snapshot.")
 else:
  m=latest["memory"]
  a,b,c=st.columns(3); a.metric("Stored items",m["count"]); b.metric("Capacity",m["capacity"]); c.metric("Rejected writes",m["rejected_count"])
  st.dataframe(m["items"],use_container_width=True,hide_index=True)
  st.caption(f"Successful writes: {m['write_count']} · Case-scoped · Values redacted.")
with policy_tab:
 st.subheader("Policy & execution budgets")
 a,b=st.columns(2)
 a.markdown("**Write policy**"); a.json({k:policy[k] for k in ("authorized_role","max_items","max_item_chars","allow_private")})
 b.markdown("**Runtime budget defaults**"); b.json(policy["budgets"])
 st.warning("Read-only view. Each run uses the package's default Policy() and Budget() values; changing this display does not change runtime enforcement.")
 st.markdown("**Write boundary**: authorization → validation → case scope → privacy → item size → duplicate → contradiction → capacity → mutation.")
 if latest: st.json(latest["metrics"])
 else: st.caption("Run a case to view consumed turns, steps, tool calls, output characters, and simulated time.")
with evidence:
 st.subheader("Evidence & trace viewer")
 if not latest: st.info("Run a case to generate an evidence trail.")
 else:
  st.code(latest["correlation_id"])
  st.markdown("**Ordered events**"); st.dataframe(latest["events"],use_container_width=True,hide_index=True)
  st.markdown("**State transitions**"); st.json(latest["state_transitions"])
  st.download_button("Download redacted trace (JSON)",json.dumps(latest,indent=2),file_name=latest["correlation_id"]+"-trace.json",mime="application/json")
with quality:
 st.subheader("Quality & requirements coverage")
 st.markdown(matrix)
 st.markdown("**Run checks locally**")
 st.code("python -m pip install -r requirements.txt\npython -m pip install -e .\npython -m pytest",language="bash")
 st.caption("GitHub Actions runs pytest on pushes, pull requests, and manual dispatches.")
 if st.session_state.run_history:
  rows=[{"correlation_id":r["correlation_id"],"status":r["status"],"memory_items":r["memory"]["count"],"events":len(r["events"])} for r in st.session_state.run_history]
  st.dataframe(rows,use_container_width=True,hide_index=True)
 else: st.caption("No runs in this browser session yet.")
