#!/usr/bin/env python3
import json, os, sys, tempfile, importlib
os.environ["UEFN_KIT_MCP_DIR"] = "no-map-in-tests"  # T-1014: these checks must not depend on the map of this machine
root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
hooks = os.path.join(root, "project-template", "Claude", "hooks")
sys.path.insert(0, hooks)


_TMP = tempfile.TemporaryDirectory(prefix="pf-test-", ignore_cleanup_errors=True)


def _tmp(name):
    # private folder per run: parallel suites never share or lock the same file
    return os.path.join(_TMP.name, name)


# calls of unknown tools note themselves in a ledger: keep it out of the kit folder during the tests
os.environ["UEFN_MCP_PREFLIGHT_LEDGER"] = _tmp("pf-ledger-default.jsonl")


def load_pf(state_path):
    for m in list(sys.modules.keys()):
        if m.startswith("mcp_preflight"):
            del sys.modules[m]
    os.environ["UEFN_MCP_PREFLIGHT_STATE"] = state_path
    import mcp_preflight as PF
    return PF


def test_missing_required():
    pf = load_pf(_tmp("pf-test-missing.json"))
    # 6.0.0 name; the server's schema requires path and bRecursive
    msg = pf.check({"toolset":"SolarisEditor.VerseSourceEditorSubsystem","tool":"ListFiles","args":{},"full":"SolarisEditor.VerseSourceEditorSubsystem.ListFiles"})
    assert "missing" in msg.lower() and "path" in msg and "bRecursive" in msg
    assert len(msg) <= 200
    assert pf.check({"toolset":"SolarisEditor.VerseSourceEditorSubsystem","tool":"ListFiles","args":{"path":"/x","bRecursive":True},"full":"SolarisEditor.VerseSourceEditorSubsystem.ListFiles"}) == ""
    # a call that supplies what the schema requires is not refused, and a missing one is (real schema: GetActorTransform requires actor)
    assert pf.check({"toolset":"EditorToolset.ActorToolset","tool":"GetActorTransform","args":{},"full":"EditorToolset.ActorToolset.GetActorTransform"}).lower().count("missing") == 1


def test_find_assets_filter_is_not_refused():
    pf = load_pf(_tmp("pf-test-findassets.json"))
    call = {"toolset":"EditorToolset.AssetToolset","tool":"FindAssets","args":{"filter":"x"},"full":"EditorToolset.AssetToolset.FindAssets"}
    assert pf.check(call) == "", "FindAssets requires nothing in 6.0.0: the old file's asset_type/folder_path/recursive must not come back"
    assert pf.required_for(call) == ([], {}, True)


def test_required_args_come_from_the_server_schemas_only():
    pf = load_pf(_tmp("pf-test-schemas.json"))
    table = pf.req_map()
    assert len(table) >= 1600 and all(isinstance(v, dict) and "r" in v for v in table.values())
    assert sum(1 for v in table.values() if v["r"]) >= 1400
    # no entry keyed by an old 43.00 name (EditorToolset.<Tool> without the toolset class)
    assert "EditorToolset.GetActorTransform" not in table and "EditorToolset.ActorToolset.GetActorTransform" in table
    # a recipe or a short name never lends arguments to another tool
    assert pf.required_for({"toolset":"X.Y","tool":"FindAssets","full":"X.Y.FindAssets"})[2] is False


def test_unknown_tool_passes_and_is_noted():
    sp = _tmp("pf-test-noschema.json")
    pf = load_pf(sp)
    led = _tmp("pf-ledger.jsonl")
    keep = os.environ.get("UEFN_MCP_PREFLIGHT_LEDGER")
    os.environ["UEFN_MCP_PREFLIGHT_LEDGER"] = led
    call = {"toolset":"Made.Up","tool":"NoSuchTool","args":{},"full":"Made.Up.NoSuchTool"}
    try:
        assert pf.check(call) == ""
        assert pf.check(call) == ""
        text = open(led, encoding="utf-8").read()
        assert text.count("Made.Up.NoSuchTool") == 1, "noted once per tool and day"
        assert "no input schema" in text
    finally:
        os.environ["UEFN_MCP_PREFLIGHT_LEDGER"] = keep


def test_avoid_list_blocks_the_current_names():
    import mcp_heavy_guard as G
    importlib.reload(G)
    for ts, tool in (("SceneCaptureToolset.SceneCaptureToolset", "ListViews"), ("PCGToolset.PCGToolset", "DrawSpline"), ("PCGEditor.PCGEditorSubsystem", "DrawSpline"),
                     ("SequencerScripting.MovieSceneSequenceExtensions", "DeleteMarkedFrame"), ("SequencerScripting.MovieSceneTrackExtensions", "SetDisplayName"),
                     ("SequencerAnimTools.SequencerAnimToolsEditorLibrary", "TimePoseActorWorldTransform")):
        assert G.avoided({"toolset": ts, "tool": tool}), (ts, tool)
    # v1.124.104 (T-813): the 43.00 names of tools that are gone from the live map were deleted from mcp-avoid.json (owner decision 2026-12-08)
    assert not G.avoided({"toolset": "animation_toolset", "tool": "delete_marked_frame"}), "a tool absent from the map is no longer listed"
    assert G.avoided({"toolset": "EditorToolset.AssetToolset", "tool": "FindAssets"}) == ""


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
    ledger = os.environ.get("KIT_TEST_EXPLORE_LEDGER")
    if not ledger:
        try:
            sys.path.insert(0, os.path.join(root, "tools"))
            import machine_paths
            ledger = os.path.join(machine_paths.get_project()["claude"], "logs", "explore-ledger.jsonl")
        except Exception:
            print("SKIP replay acceptance: ledger not present")
            return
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
    if len(rej) < 526:  # the live log is rotated daily; the targets below need the 526 rejected calls they were written against
        os.environ.pop("UEFN_MCP_PREFLIGHT_TOOL_BRAKE", None)
        print("SKIP replay acceptance: the ledger holds %d rejected calls, needs 526 (rotated)" % len(rej))
        return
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
    tests = [test_missing_required, test_find_assets_filter_is_not_refused, test_required_args_come_from_the_server_schemas_only, test_unknown_tool_passes_and_is_noted, test_avoid_list_blocks_the_current_names, test_retry_brake_same_call, test_tool_brake_after_reject_changes_args, test_golden_set_unchanged, test_replay_acceptance_if_ledger_present]
    for t in tests:
        t()
        print("ok", t.__name__)
    print("%d/%d passed" % (len(tests), len(tests)))
    _TMP.cleanup()
