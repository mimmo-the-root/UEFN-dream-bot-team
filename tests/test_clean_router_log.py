"""T-220: tools/clean_router_log.py moves the known test-model lines out of router-calls.jsonl (fixture, temp dir only)."""
import json, os, subprocess, sys, tempfile
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
TOOL = os.path.join(ROOT, "tools", "clean_router_log.py")
d = tempfile.mkdtemp()
log = os.path.join(d, "router-calls.jsonl")
def row(m): return json.dumps({"ts": "t", "event": "router_call", "track": "session", "model": m})
fake = ["fake-free", "claude-plan/claude-x", "ok/good-coder-model", "ok/pinned-model", "local-safety"]
real = ["openrouter/real-a", "claude-plan/claude", "good/model"]
lines = [row(m) for m in real[:2] + fake + real[2:]] + ["not json at all"]
open(log, "w", encoding="utf-8", newline="\n").write("\n".join(lines) + "\n")
original = open(log, "rb").read()
def run(*a): return subprocess.run([sys.executable, TOOL, log] + list(a), capture_output=True, text=True, encoding="utf-8", errors="replace")
r = run()  # dry-run is the default
assert r.returncode == 0, r.stderr
assert "5" in r.stdout and open(log, "rb").read() == original, "dry-run must not change anything"
assert not os.path.exists(log + ".bak") and not os.path.exists(os.path.join(d, "router-calls.test-removed.jsonl"))
r = run("--apply")
assert r.returncode == 0, r.stderr
kept = [ln for ln in open(log, encoding="utf-8").read().splitlines()]
assert len(kept) == 4 and "not json at all" in kept, kept
assert [json.loads(k)["model"] for k in kept if k.startswith("{")] == real, kept
removed = [json.loads(x)["model"] for x in open(os.path.join(d, "router-calls.test-removed.jsonl"), encoding="utf-8") if x.strip()]
assert removed == fake, removed
assert open(log + ".bak", "rb").read() == original, "a .bak copy of the original is kept"
r = run("--apply")  # idempotent
assert r.returncode == 0 and len([x for x in open(log, encoding="utf-8")]) == 4
print("ok clean_router_log")
