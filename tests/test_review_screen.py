"""T-196: review screen: a fixture batch of 10 packages is grouped by kind, reviewed with one tap each, reason codes land in the T-193 lessons file, human edits are stored, numbers are computed, the page and the server route exist."""
import json
import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HOOKS = ROOT / "project-template" / "Claude" / "hooks"
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(HOOKS))
import review_queue as RQ

tmp = tempfile.mkdtemp(prefix="t196-")
relay = os.path.join(tmp, "Claude", "relay")
for d in ("outbox", "done", "review"):
    os.makedirs(os.path.join(relay, d))
kinds = ["code"] * 5 + ["doc"] * 3 + ["analysis"] * 2
for i, kind in enumerate(kinds):
    pid = "pkg-%d" % (500 + i)
    with open(os.path.join(relay, "done", "%d-t-%d-x.md" % (500 + i, i)), "w", encoding="utf-8", newline="\n") as f:
        f.write("id: %s\ntitle: T-%d thing\nkind: %s\n" % (pid, i, kind))
    with open(os.path.join(relay, "outbox", "%d-t-%d-x.result.md" % (500 + i, i)), "w", encoding="utf-8", newline="\n") as f:
        f.write("Status: Done\nbranch r1/%s\nsha abc%d\ntests 270/273\n" % (pid, i))
    with open(os.path.join(relay, "outbox", "%d-t-%d-x.diff" % (500 + i, i)), "w", encoding="utf-8", newline="\n") as f:
        f.write("+line %d\n" % i)

pk = RQ.load_packages(relay)
assert len(pk) == 10, len(pk)
g = RQ.group_by_kind(pk)
assert {k: len(v) for k, v in g.items()} == {"code": 5, "doc": 3, "analysis": 2}, g.keys()
assert pk[0]["diff"].startswith("+line"), pk[0]
assert all(p["review"] is None for p in pk)
assert "wrong-scope" in RQ.REASON_CODES and "bad-command" in RQ.REASON_CODES

# reject without a code is refused; approve needs none
try:
    RQ.record_decision(relay, "pkg-500", "reject", seconds=4)
    raise SystemExit("FAIL reject without reason code accepted")
except ValueError:
    pass
RQ.record_decision(relay, "pkg-500", "approve", seconds=6)
RQ.record_decision(relay, "pkg-501", "reject", reason_code="bad-command", seconds=10)
RQ.record_decision(relay, "pkg-502", "reject", reason_code="bad-command", seconds=20, edit="python x.py instead of python -c")
RQ.record_decision(relay, "pkg-503", "reject", reason_code="other", seconds=30)
for i in range(504, 510):
    RQ.record_decision(relay, "pkg-%d" % i, "approve", seconds=8)
st = RQ.stats(relay)
assert st["reviewed"] == 10 and st["rejected"] == 3 and st["approved"] == 7, st
assert abs(st["avg_seconds"] - 11.4) < 0.01, st
assert abs(st["reject_with_reason_share"] - 2 / 3) < 0.01, st
assert all(p["review"] for p in RQ.load_packages(relay))
ex = [json.loads(l) for l in open(os.path.join(relay, "review", "examples.jsonl"), encoding="utf-8")]
assert len(ex) == 1 and ex[0]["id"] == "pkg-502", ex

lessons = os.path.join(tmp, "Claude", "docs", "RELEASE-LESSONS.md")
added = RQ.promote(relay, lessons)
assert len(added) == 1 and "python -c" in added[0] and "seen 2 times" in added[0], added
assert RQ.promote(relay, lessons) == []
assert "other" not in open(lessons, encoding="utf-8").read().split("seen 2")[0].lower().replace("# release lessons", "")

# page and server
page = (HOOKS / "agent-console-review.html").read_text(encoding="utf-8-sig")
for needle in ('/review-queue', '/review-decision', "data-kind", "reason", "seconds per review", "merge and the publish"):
    assert needle in page, needle
srv = (HOOKS / "agent-console-server.py").read_text(encoding="utf-8-sig")
assert "/review-queue" in srv and "/review-decision" in srv and "agent-console-review.html" in srv
print("PASS review screen: 10 packages, %d rejects, reason codes promoted" % st["rejected"])
