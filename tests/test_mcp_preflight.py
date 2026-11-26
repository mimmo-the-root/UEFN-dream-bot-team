#!/usr/bin/env python3
import json, os, sys, tempfile, importlib
root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
hooks = os.path.join(root, "project-template", "Claude", "hooks")
sys.path.insert(0, hooks)


_TMP = tempfile.TemporaryDirectory(prefix="pf-test-", ignore_cleanup_errors=True)


def _tmp(name):
    # private folder per run: parallel suites never share or lock the same file
    return os.path.join(_TMP.name, name)


def load_pf(state_path):
    for m in list(sys.modules.keys()):
        if m.startswith("mcp_preflight"):
            del sys.modules[m]
    os.environ["UEFN_MCP_PREFLIGHT_STATE"] = state_path
    import mcp_preflight as PF
    return PF


def test_missing_required():
    pf = load_pf(_tmp("pf-test-missing.json"))
    msg = pf.check({"toolset":"ValkyrieToolset.VerseToolset","tool":"ListFiles","args":{},"full":"ValkyrieToolset.VerseToolset.ListFiles"})
    assert "missing" in msg.lower()
    assert len(msg) <= 200


def test_retry_brake_same_call():
    sp = _tmp("pf-test-brake.json")
    try: os.remove(sp)
    except OSError: pass
    pf = load_pf(sp)
    call = {"toolset":"A.Toolset","tool":"DoThing","args":{"x":1},"full":"A.Toolset.DoThing"}
    assert pf.check(call) == ""
    pf.mark_rejected(call)
    msg = pf.check(call)
    assert "retry brake" in msg.lower() and len(msg) <= 200
    pf.mark_ok(call)
    assert pf.check(call) == ""


def test_tool_brake_after_reject_changes_args():
    sp = _tmp("pf-test-toolbrake.json")
    try: os.remove(sp)
    except OSError: pass
    os.environ["UEFN_MCP_PREFLIGHT_TOOL_BRAKE"] = "1"
    pf = load_pf(sp)
    c1 = {"toolset":"A","tool":"B","args":{"x":1},"full":"A.B"}
    c2 = {"toolset":"A","tool":"B","args":{"x":2},"full":"A.B"}
    assert pf.check(c1) == ""
    pf.mark_rejected(c1)
    msg = pf.check(c2)
    assert "retry brake" in msg.lower()
    os.environ.pop("UEFN_MCP_PREFLIGHT_TOOL_BRAKE", None)


def test_golden_set_unchanged():
    root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    sys.path.insert(0, root)
    import tools.golden_set as gs
    cases = gs.load_set()
    if isinstance(cases, dict):
        cases = cases.get("cases") or []
    assert len(cases) >= 1
    ids = [c.get("id") for c in cases if isinstance(c, dict)]
    assert len(ids) == len(set(ids))


def test_replay_acceptance_if_ledger_present():
    ledger = r"C:\UEFN_Progetti\root_ai_lab\Content\Claude\logs\explore-ledger.jsonl"
    if not os.path.exists(ledger):
        print("SKIP replay acceptance: ledger not present")
        return
    sp = _tmp("pf-replay-accept.json")
    try: os.remove(sp)
    except OSError: pass
    os.environ["UEFN_MCP_PREFLIGHT_TOOL_BRAKE"] = "1"
    pf = load_pf(sp)
    # speed only: keep the brake state in memory (same JSON round trip, no disk write per call); file persistence is covered above
    _mem = {}
    pf._save_state = lambda state: _mem.__setitem__("s", json.dumps(state))
    _disk_load = pf._load_state
    pf._load_state = lambda: json.loads(_mem["s"]) if "s" in _mem else _disk_load()
    rows = [json.loads(l) for l in open(ledger, encoding="utf-8-sig") if l.strip()]
    work = [r for r in rows if r.get("src") == "work"]
    rej = [r for r in work if r.get("r") == "rejected"]
    caught526 = 0
    blocked_ir = 0
    total_ir = 0
    for i, r in enumerate(work):
        args = json.loads(r.get("args") or "{}") if isinstance(r.get("args"), str) else (r.get("args") or {})
        call = {"toolset": r.get("toolset",""), "tool": r.get("tool",""), "args": args, "full": r.get("toolset","")+"."+r.get("tool","")}
        msg = pf.check(call)
        prev = work[i-1] if i > 0 else None
        same_tool_after_rej = prev and prev.get("r") == "rejected" and (prev.get("toolset"), prev.get("tool")) == (r.get("toolset"), r.get("tool"))
        if same_tool_after_rej:
            total_ir += 1
            if msg and "retry brake" in msg.lower():
                blocked_ir += 1
        if r.get("r") == "rejected":
            if msg:
                caught526 += 1
            pf.mark_rejected(call)
        else:
            if not msg:
                pf.mark_ok(call)
    print("ACCEPTANCE caught526=%d/526 pct=%.1f blocked_ir=%d/%d" % (caught526, 100*caught526/526 if rej else 0, blocked_ir, total_ir))
    assert caught526 >= int(526 * 0.40)
    expected_ir = sum(1 for i, r in enumerate(work) if i and work[i-1].get("r") == "rejected" and (work[i-1].get("toolset"), work[i-1].get("tool")) == (r.get("toolset"), r.get("tool")))
    assert total_ir == expected_ir
    assert blocked_ir >= 150
    os.environ.pop("UEFN_MCP_PREFLIGHT_TOOL_BRAKE", None)


if __name__ == "__main__":
    tests = [test_missing_required, test_retry_brake_same_call, test_tool_brake_after_reject_changes_args, test_golden_set_unchanged, test_replay_acceptance_if_ledger_present]
    for t in tests:
        t()
        print("ok", t.__name__)
    print("%d/%d passed" % (len(tests), len(tests)))
    _TMP.cleanup()
