"""T-193: five rejections promote only the repeated reason, the relay plan prints it, and gate rules enforce its check."""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "project-template" / "Claude" / "hooks"))
os.environ["KIT_GLOBAL_SETTINGS"] = os.path.join(tempfile.gettempdir(), "t193-no-global-kit-settings.json")
import promote_lessons as P
import relay_plan as RP

tmp = tempfile.mkdtemp(prefix="t193-")
fixture = ROOT / "tests" / "fixtures" / "rejections-promotion.jsonl"
lessons = os.path.join(tmp, "RELEASE-LESSONS.md")
reasons = P.read_rejections(str(fixture))
assert len(reasons) == 5, reasons
added = P.promote(reasons, P.read_lessons(lessons), "2026-11-25")
assert len(added) == 1, added
assert "python -c is not an allowed acceptance command" in added[0], added
assert "CHECK: python -c" in added[0], added
for other in ("release note must name", "restart the console", "personal path"):
    assert other not in added[0], added
P.append_lessons(lessons, added)
assert P.promote(reasons, P.read_lessons(lessons), "2026-11-25") == []
print("PROMOTED %d" % len(added))
print(added[0])

box = os.path.join(tmp, "Claude", "relay")
for d in ("inbox", "running", "done", "outbox"):
    os.makedirs(os.path.join(box, d))
os.makedirs(os.path.join(tmp, "Claude", "docs"), exist_ok=True)
with open(os.path.join(tmp, "Claude", "docs", "RELEASE-LESSONS.md"), "w", encoding="utf-8", newline="\n") as f:
    f.write(P.read_lessons(lessons))
p = RP.plan(box, tmp)
assert p["release_lessons"], p
r = subprocess.run([sys.executable, str(ROOT / "project-template" / "Claude" / "hooks" / "relay_plan.py"), tmp],
                   capture_output=True, text=True)
assert r.returncode == 0, r.stderr
data = json.loads(r.stdout)
assert data["release_lessons"] == p["release_lessons"], data
print("relay_plan CLI release_lessons: %s" % data["release_lessons"][0])

checker = ROOT / "tools" / "check_gate_rules.py"
decisions = ROOT / "docs" / "DECISIONS.md"
ok = subprocess.run([sys.executable, str(checker), "--lessons", lessons], capture_output=True, text=True)
assert ok.returncode == 0, ok.stdout + ok.stderr
assert "1 promoted lesson rule(s) enforced" in ok.stdout, ok.stdout
print([line for line in ok.stdout.splitlines() if line.startswith("GATE RULES OK")][0])

source = (ROOT / "tools" / "gate.py").read_text(encoding="utf-8")
needle = 'not any(p.lower() in ("-c", "-e") for p in parts[1:])'
assert needle in source
loose = os.path.join(tmp, "gate.py")
with open(loose, "w", encoding="utf-8", newline="\n") as f:
    f.write(source.replace(needle, "True", 1))
bad = subprocess.run([sys.executable, str(checker), "--gate", loose, "--decisions", str(decisions),
                      "--lessons", lessons], capture_output=True, text=True)
assert bad.returncode != 0, bad.stdout
print([line for line in bad.stdout.splitlines() if "promoted lesson rule" in line][0])
print("OK")
