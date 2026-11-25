import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HOOK = ROOT / "project-template" / "Claude" / "hooks" / "island_code_capture.py"

ok = True


def check(name, cond):
    global ok
    print(("ok   " if cond else "FAIL ") + name)
    ok = ok and cond


def run(project, prompt):
    env = dict(os.environ, CLAUDE_PROJECT_DIR=project)
    return subprocess.run([sys.executable, str(HOOK)], input=json.dumps({"prompt": prompt, "cwd": project}),
                          text=True, capture_output=True, env=env, encoding="utf-8", errors="replace")


with tempfile.TemporaryDirectory() as d:
    docs = Path(d) / "Claude" / "docs"
    docs.mkdir(parents=True)
    saved = docs / ".island-code"

    r = run(d, "no code here")
    check("no code means no output", r.returncode == 0 and r.stdout == "" and not saved.exists())

    r = run(d, "my island 1234-5678-9012")
    msg = ""
    if r.stdout:
        msg = json.loads(r.stdout)["hookSpecificOutput"]["additionalContext"]
    check("first code is saved once", r.returncode == 0 and saved.read_text(encoding="utf-8") == "1234-5678-9012\n")
    check("save is announced", "saved to Claude/docs/.island-code" in msg and "Do NOT copy it" in msg)

    r = run(d, "the same island 1234-5678-9012 again")
    check("same code is silent", r.returncode == 0 and r.stdout == "")

    r = run(d, "a competitor island 2222-3333-4444")
    msg = json.loads(r.stdout)["hookSpecificOutput"]["additionalContext"]
    check("a different code is refused", saved.read_text(encoding="utf-8") == "1234-5678-9012\n")
    check("a different code asks the owner", "Ask the owner" in msg and "2222-3333-4444" in msg)

    r = run(d, "a private test code 9999-9999-9999")
    check("private test code is ignored", r.returncode == 0 and r.stdout == "")
    check("private test code does not overwrite", saved.read_text(encoding="utf-8") == "1234-5678-9012\n")

    p = subprocess.run([sys.executable, str(HOOK)], input="not json", text=True, capture_output=True,
                       env=dict(os.environ, CLAUDE_PROJECT_DIR=d), encoding="utf-8", errors="replace")
    check("bad input never fails a prompt", p.returncode == 0 and p.stdout == "")

with tempfile.TemporaryDirectory() as d:
    r = run(d, "an island 1234-5678-9012")
    check("no docs folder means no write", r.returncode == 0 and r.stdout == "")

sys.exit(0 if ok else 1)
