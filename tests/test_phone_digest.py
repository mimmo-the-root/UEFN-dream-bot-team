"""Only owner-only steps reach the phone digest; no secret or personal identifier does."""
import contextlib
import io
import json
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import phone_digest as P

FAKE_KEY = "FAKE-KEY-0123456789abcdef"
FAKE_PATH = r"C:\Users\FakeOwner\Desktop\notes.txt"  # privacy-scan: allow

checks = []
def check(name, ok):
    checks.append((name, ok))

with tempfile.TemporaryDirectory() as d:
    docs = os.path.join(d, "Claude", "docs")
    os.makedirs(docs)
    with open(os.path.join(docs, "OWNER-STEPS.md"), "w", encoding="utf-8") as f:
        f.write("# Owner steps\n\n## Setup\n\n- [x] **Assign RoundTimer**\n\n"
                "## Gameplay\n\n- [ ] **Play one round**\n\n"
                "## Agent tasks\n\n- [ ] **Rotate the model**\n")
    state = os.path.join(d, "owner-state.json")
    with open(state, "w", encoding="utf-8") as f:
        json.dump({"steps": [
            {"title": "Pick the teams", "status": "needs owner"},
            {"title": "Sign in on the phone", "status": "blocked",
             "note": "File %s, api_key = %s, contact owner@example.org" % (FAKE_PATH, FAKE_KEY)},
            {"title": "Internal cleanup", "status": "agent"},
        ]}, f)
    out = P.build([d], [state])
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = P.main(["--project", d, "--state", state])

check("owner steps are listed", all(x in out for x in ("Assign RoundTimer", "Play one round", "Pick the teams", "Sign in on the phone")))
check("agent tasks are not listed", "Rotate the model" not in out and "Internal cleanup" not in out)
check("all three statuses are shown", all(x in out for x in ("[done]", "[blocked]", "[needs owner]")))
check("fake key is not printed", FAKE_KEY not in out and FAKE_KEY not in buf.getvalue())
check("fake Windows path is not printed", "FakeOwner" not in out and "notes.txt" not in out)
check("email is not printed", "owner@example.org" not in out)
check("redaction marker is shown", out.count(P.ANON) >= 3)
check("digest is local CLI output", rc == 0 and buf.getvalue() == out)
bad = [n for n, ok in checks if not ok]
print("ok test_phone_digest: %d checks" % len(checks) if not bad else "FAIL test_phone_digest: %s" % ", ".join(bad))
sys.exit(1 if bad else 0)
