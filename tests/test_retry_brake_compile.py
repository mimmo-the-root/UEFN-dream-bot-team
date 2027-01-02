#!/usr/bin/env python3
"""T-1069: the retry brake never stops a compile, and a refusal by the brake does not restart its 24 hours."""
import json, os, subprocess, sys, tempfile

root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
H = os.path.join(root, "project-template", "Claude", "hooks")
sys.path.insert(0, H)
TMP = tempfile.mkdtemp(prefix="pf-compile-")
os.environ["UEFN_MCP_PREFLIGHT_STATE"] = os.path.join(TMP, "state.json")
os.environ["UEFN_MCP_PREFLIGHT_LEDGER"] = os.path.join(TMP, "ledger.jsonl")
os.environ["UEFN_KIT_MCP_DIR"] = os.path.join(TMP, "no-map")
import mcp_preflight as PF  # noqa: E402


def call(toolset, tool, args):
    return {"toolset": toolset, "tool": tool, "args": args, "full": toolset + "." + tool}


def hook(name, c):
    p = {"tool_name": "mcp__unreal-mcp__call_tool", "tool_input": {"toolset_name": c["toolset"], "tool_name": c["tool"], "arguments": c["args"]}}
    r = subprocess.run([sys.executable, os.path.join(H, name)], input=json.dumps(p), capture_output=True, text=True, env=dict(os.environ))
    return r.stdout.strip()


def test_compiles_are_never_braked():
    for toolset, tool, args in (("ValkyrieToolset.VerseToolset", "BuildAll", {}),
                                ("editor_toolset.toolsets.material.MaterialTools", "recompile", {"material": "/M"}),
                                ("UMGToolSet.UMGToolSet", "CompileWidgetBlueprint", {"widgetBlueprint": "/W"}),
                                ("EditorToolset.ProgrammaticToolset", "execute_tool_script", {"script": "execute_tool('ValkyrieToolset.VerseToolset', 'BuildAll', {})"})):
        c = call(toolset, tool, args)
        PF.mark_rejected(c)
        assert "retry brake" not in PF.check(c), (tool, PF.check(c))


def test_a_brake_refusal_does_not_restart_the_24_hours():
    c = {"toolset": "A.Toolset", "tool": "DoThing", "args": {"x": 1}}  # the shape the hooks read from this payload
    PF.mark_rejected(c)
    first = PF._load_state()["rejected"][PF.call_key(c)]["ts"]
    for name in ("mcp_preflight.py", "mcp_heavy_guard.py"):
        assert "retry brake" in hook(name, c), name + " must still refuse the identical rejected call"
        assert PF._load_state()["rejected"][PF.call_key(c)]["ts"] == first, name + " restarted the brake"


def main():
    for f in (test_compiles_are_never_braked, test_a_brake_refusal_does_not_restart_the_24_hours):
        f()
    print("PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
