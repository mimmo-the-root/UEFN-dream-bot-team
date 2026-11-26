"""Guard (T-220): the router test must never write into a live router-calls.jsonl, even when the environment points at one."""
import hashlib, os, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
lab = tempfile.mkdtemp()
logs = os.path.join(lab, "Claude", "logs")
os.makedirs(logs)
live = os.path.join(logs, "router-calls.jsonl")
with open(live, "w", encoding="utf-8", newline="\n") as f:
    f.write('{"ts": "2026-01-01T00:00:00", "event": "router_call", "track": "session", "model": "real/model"}\n')
def digest():
    return hashlib.sha256(open(live, "rb").read()).hexdigest()
before = digest()
env = dict(os.environ, DREAM_ROUTER_CALLS=live, DREAM_ROUTER_LAB=os.path.join(lab, "Claude"), UEFN_LAB=os.path.join(lab, "Claude"),
           CLAUDE_PROJECT_DIR=lab, UEFN_KIT_NO_CONSOLE="1")
r = subprocess.run([sys.executable, os.path.join(HERE, "test_dream_router.py")], capture_output=True, text=True, env=env,
                   timeout=280, encoding="utf-8", errors="replace")
assert r.returncode == 0, (r.stdout + r.stderr)[-1500:]
assert digest() == before, "test_dream_router.py wrote into the live router-calls.jsonl"
print("ok live logs untouched")
