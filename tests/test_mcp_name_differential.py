"""T-816: differential test of the MCP migration (UEFN 43.00). The same recorded call is sent once with the old names (one call_tool
dispatcher, long toolset path) and once with the new names (one MCP tool per action), and what the kit does with it must be the same.
Offline: calls come from the saved ledgers and recipe files, the old-to-new names from hooks/mcp-names-43.json."""
import glob
import json
import os
import re
import sys
import tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
HOOKS = os.path.join(ROOT, "project-template", "Claude", "hooks")
os.environ["UEFN_KIT_MCP_DIR"] = tempfile.mkdtemp()  # no avoid list or map of this computer
sys.path.insert(0, HOOKS)
import editor_changes as EC  # noqa: E402
import mcp_heavy_guard as G  # noqa: E402
import mcp_names as N  # noqa: E402
import mcp_owner as O  # noqa: E402
import mcp_readonly_allow as RO  # noqa: E402
import mcp_work_log as W  # noqa: E402


def load(*parts):
    with open(os.path.join(ROOT, *parts), encoding="utf-8") as f:
        return json.load(f)


NAMES = load("project-template", "Claude", "hooks", "mcp-names-43.json")["names"]  # "old.toolset/tool" -> "NewToolset/Tool"
SCHEMAS = load("project-template", "Claude", "hooks", "mcp-required-args.json")


def walk(node):
    """Every {toolset, tool, args} found anywhere in a saved file."""
    if isinstance(node, dict):
        ts, tool = node.get("toolset") or node.get("toolset_name"), node.get("tool") or node.get("tool_name")
        if isinstance(ts, str) and isinstance(tool, str):
            args = node.get("args", node.get("arguments", {}))
            if isinstance(args, str):
                try:
                    args = json.loads(args)
                except ValueError:
                    args = {}
            yield ts, tool, args if isinstance(args, dict) else {}
        for v in node.values():
            yield from walk(v)
    elif isinstance(node, list):
        for v in node:
            yield from walk(v)


def recorded_calls():
    """(old key, args) of every saved call whose tool was renamed."""
    calls = []
    with open(os.path.join(ROOT, "tests", "fixtures", "mcp-cost-ledger.jsonl"), encoding="utf-8") as f:
        calls += list(walk([json.loads(x) for x in f if x.strip()]))
    files = [os.path.join(ROOT, "data", "mcp-golden.json")] + glob.glob(os.path.join(ROOT, "tests", "fixtures", "mcp-*.json")) \
        + glob.glob(os.path.join(ROOT, "tests", "fixtures", "mcp-golden", "*.json")) + glob.glob(os.path.join(ROOT, "data", "mcp-battery", "*.json"))
    for path in files:
        calls += list(walk(load(path)))
    out, seen = [], set()
    for ts, tool, args in calls:
        key = "%s/%s" % (ts, tool)
        mark = key + json.dumps(args, sort_keys=True)
        if key in NAMES and mark not in seen:
            seen.add(mark)
            out.append((key, args))
    return out


def payloads(old_key, args):
    ts, tool = old_key.split("/", 1)
    old = {"tool_name": N.PREFIX + "call_tool", "tool_input": {"toolset_name": ts, "tool_name": tool, "arguments": args}}
    new_ts, new_tool = NAMES[old_key].split("/", 1)
    full = next((k for k in SCHEMAS if k.split(".")[0] == new_ts and k.rsplit(".", 1)[-1] == new_tool), new_ts + "." + new_tool)
    new = {"tool_name": N.PREFIX + full.replace(".", "_"), "tool_input": args}
    for p in (old, new):
        p.update(session_id="s", hook_event_name="PostToolUse", tool_response={"ok": True})
    return old, new


def refused(payload):
    """What the guard decides, without the schema pre-flight (the server renamed the arguments too, so only the new names have a schema)."""
    c = N.read(payload)
    return bool(G.verdict(c["tool"], c["args"], N.script_text(c)) or G.avoided(c) or G.denied(c))


CALLS = recorded_calls()
CHANGES = re.compile(r"^(Set|Save|Update|Modify|Move|Rename|Write|Apply|Execute|Run|Start|Stop|Publish|Push|Compile|Attach|Detach)")


def test_there_are_recorded_calls_to_compare():
    assert len(CALLS) >= 20, "only %d recorded calls have a new name" % len(CALLS)


def test_same_call_is_read_the_same():
    bad = []
    for key, args in CALLS:
        old, new = payloads(key, args)
        a, b = N.read(old), N.read(new)
        if not (N.norm(b["tool"]) == N.norm(NAMES[key].split("/")[1]) and a["args"] == b["args"] == args):
            bad.append("%s: new shape reads tool %r" % (key, b["tool"]))
    assert not bad, "\n".join(bad[:10])


def test_same_call_is_guarded_the_same():
    bad = ["%s: old %s, new %s" % (key, refused(o), refused(n)) for key, args in CALLS
           for o, n in [payloads(key, args)] if refused(o) != refused(n)]
    assert not bad, "\n".join(bad[:10])


def test_same_call_is_logged_and_locked_the_same():
    bad = []
    for key, args in CALLS:
        old, new = payloads(key, args)
        a, b = W.row_from_payload(old), W.row_from_payload(new)
        if (a["r"], a["args"]) != (b["r"], b["args"]):
            bad.append("%s: log row differs" % key)
        writes = EC.is_write(N.read(old)["tool"]), EC.is_write(N.read(new)["tool"])
        if writes[0] != writes[1]:
            bad.append("%s: editor lock old writes=%s, new writes=%s" % ((key,) + writes))
    assert not bad, "\n".join(bad[:10])


def test_new_names_never_auto_allow_a_call_that_writes():
    """The one intended difference: a read has its own tool name now, so it can be allowed without a prompt. A write never."""
    bad = []
    for key in NAMES:
        _, new = payloads(key, {})
        tool = NAMES[key].split("/")[1]
        if RO.decide(new["tool_name"]) == "allow" and (EC.CREATE_WORDS.match(tool) or EC.DELETE_WORDS.match(tool) or CHANGES.match(tool)):
            bad.append(new["tool_name"])
    assert not bad, "\n".join(bad[:10])


def test_every_tool_is_refused_under_both_names_or_neither():
    bad = ["%s -> %s: old %s, new %s" % (key, NAMES[key], refused(o), refused(n)) for key in NAMES
           for o, n in [payloads(key, {"folder_path": "/x"})] if refused(o) != refused(n)]
    assert not bad, "\n".join(bad[:10])


def test_owner_changes_only_where_the_toolset_was_renamed_and_never_shares_a_write():
    """Intended difference: the old long names fell under broad rules (all of editor_toolset was verse-dev); 43.00's toolsets give each
    tool a finer owner. It may only happen for these old toolsets, and a changing tool must never become the read everybody shares."""
    bad = []
    for key in NAMES:
        old, new = (N.read(p) for p in payloads(key, {}))
        a, b = O.owner(old["toolset"], old["tool"]), O.owner(new["toolset"], new["tool"])
        if a != b and key.split("/")[0].split(".")[0] not in ("editor_toolset", "EditorToolset", "ValkyrieToolset"):
            bad.append("%s: owner %s became %s" % (key, a, b))
        tool = NAMES[key].split("/")[1]
        if b == "scene-scout" and (EC.CREATE_WORDS.match(tool) or EC.DELETE_WORDS.match(tool) or CHANGES.match(tool)):
            bad.append("%s: a change shared as a read" % key)
    assert not bad, "\n".join(bad[:10])


if __name__ == "__main__":
    failures = 0
    for name, test in sorted(globals().items()):
        if name.startswith("test_") and callable(test):
            try:
                test()
                print("  PASS %s" % name)
            except AssertionError as e:
                failures += 1
                print("  FAIL %s: %s" % (name, e))
    print("compared %d recorded calls, %d renamed tools" % (len(CALLS), len(NAMES)))
    sys.exit(1 if failures else 0)
