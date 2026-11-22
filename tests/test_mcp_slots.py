"""uefn_mcp.py + mcp_slots.py: the slot limiter is opt-in and serializes parallel calls (T-021)."""
import json, os, sys, tempfile, threading, time

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
HOOKS = os.path.join(ROOT, "project-template", "Claude", "hooks")
sys.path.insert(0, HOOKS)
import uefn_mcp as U
import mcp_slots as S

tmp = tempfile.mkdtemp()
S.SLOTS_FILE = os.path.join(tmp, "mcp-slots.lock")
S.LOG_FILE = os.path.join(tmp, "mcp-slots.jsonl")
S.DEFAULT_SLOTS = 1
U.SLOT_TIMEOUT = 2.0
TOOL = "Toolset.Toolset.Ping"

state = {"active": 0, "peak": 0, "calls": 0}
guard = threading.Lock()


class FakeClient:
    def list_tools(self):
        return [{"name": TOOL}]

    def call(self, tool, args):
        with guard:
            state["active"] += 1
            state["calls"] += 1
            state["peak"] = max(state["peak"], state["active"])
        time.sleep(0.05)
        with guard:
            state["active"] -= 1
        return "pong"


U.port_up = lambda *a, **k: True
U.client = lambda *a, **k: FakeClient()
U.guard = lambda *a, **k: None
U.log = lambda *a, **k: None

# 1. with no limit configured the dispatch path is unchanged: no lock file, no slot log
os.environ.pop("UEFN_MCP_SLOTS", None)
assert U.limiter() is None
code, text = U.call(TOOL, {})
assert code == 0 and text == "pong" and state["peak"] == 1, (code, text)
assert not os.path.exists(S.SLOTS_FILE) and not os.path.exists(S.LOG_FILE), "no slot files without a limit"

# 2. with one slot, parallel calls never overlap; every call is logged and the slot is freed
os.environ["UEFN_MCP_SLOTS"] = "1"
assert U.limiter() is S
state.update(active=0, peak=0, calls=0)
results = []


def worker():
    results.append(U.call(TOOL, {}))


threads = [threading.Thread(target=worker) for _ in range(4)]
for t in threads:
    t.start()
for t in threads:
    t.join()
assert all(r == (0, "pong") for r in results) and state["calls"] == 4, results
assert state["peak"] == 1, "two calls held a slot at once: %d" % state["peak"]
assert S.get_slots_in_use() == 0, "slot was not released"
rows = [json.loads(line) for line in open(S.LOG_FILE, encoding="utf-8")]
assert len(rows) == 4 and all(r["tool"] == TOOL and r["ok"] is True for r in rows), rows
assert all(r["waited_ms"] >= 0 and r["took_ms"] >= 0 for r in rows), rows

# 3. an exhausted slot limit returns a code instead of crashing, and never reaches the editor
S.acquire_slot("held", timeout=1)
before = state["calls"]
U.SLOT_TIMEOUT = 0.15
code, text = U.call(TOOL, {})
assert code == 7 and "slot limit" in text and state["calls"] == before, (code, text)
S.release_slot(ok=True, tool="held")
U.SLOT_TIMEOUT = 2.0

# 4. turning the limit off again leaves the dispatch path unchanged, even with an old log
os.environ.pop("UEFN_MCP_SLOTS", None)
before = state["calls"]
before_rows = len(open(S.LOG_FILE, encoding="utf-8").readlines())
code, text = U.call(TOOL, {})
assert code == 0 and state["calls"] == before + 1, (code, text)
assert len(open(S.LOG_FILE, encoding="utf-8").readlines()) == before_rows, "wrote a slot line with no limit"

# 5. a slot whose timestamp is older than STALE_SECONDS is recovered, not waited on
os.environ["UEFN_MCP_SLOTS"] = "1"
S._save_slots({"0": time.time() - S.STALE_SECONDS - 10})
waited = S.acquire_slot("stale", timeout=1)
assert waited < 1000, "stale slot not freed, waited %dms" % waited
S.release_slot(ok=True, tool="stale")
assert S.get_slots_in_use() == 0
print("ok mcp_slots")
