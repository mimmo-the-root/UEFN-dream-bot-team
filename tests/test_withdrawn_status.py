"""T-800: Withdrawn / ritirato / cancelled / dropped count as closed (out of scope) in every place that decides if a roadmap row is open."""
import os, re, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).parent.parent
H = ROOT / "project-template" / "Claude" / "hooks"
sys.path.insert(0, str(H))
import status_words, score, fix_request, docs_lint  # noqa: E402
ok = lambda c, m: (print(("PASS " if c else "FAIL ") + m), c or sys.exit(1))

WORDS = ["Withdrawn", "Withdrawn (replaced by T-790)", "ritirato", "cancelled", "Canceled", "dropped", "Out of scope", "Fuori scope"]
OPEN_ST = ["To do", "In progress 40%", "Planned", "Blocked", "Done"]
for w in WORDS:
    ok(status_words.is_out_of_scope(w), "shared definition: %r is out of scope" % w)
for w in OPEN_ST:
    ok(not status_words.is_out_of_scope(w), "shared definition: %r is not out of scope" % w)

# score.py: closed rows are skipped, every other row is kept
d = tempfile.mkdtemp()
docs = os.path.join(d, "Claude", "docs"); os.makedirs(docs)
rows = [("T-%03d" % (i + 1), "Task number %d" % i, st, "x", "P1", "P0-R1") for i, st in enumerate(WORDS + OPEN_ST)]
hdr = "| ID | Feature | Status | Acceptance criteria | Priority | Release |\n|---|---|---|---|---|---|\n"
Path(docs, "ROADMAP.md").write_text("# Roadmap\n\n## Tasks\n\n" + hdr + "\n".join("| %s | %s | %s | %s | %s | %s |" % r for r in rows) + "\n")
got = {t["status"] for t in score.tasks(d)}
ok(got == set(OPEN_ST), "score.tasks keeps To do/In progress/Planned/Blocked/Done only: %s" % sorted(got))

# fix_request OPEN and open_tasks.OPEN never treat the closed words as open
import open_tasks
for w in WORDS:
    ok(not fix_request.OPEN.match(w.lower()), "fix_request OPEN refuses %r" % w)
    ok(not w.startswith(open_tasks.OPEN), "open_tasks refuses %r" % w)
for w in OPEN_ST:
    if w != "Done" and w != "Planned":
        ok(fix_request.OPEN.match(w.lower()), "fix_request OPEN accepts %r" % w)
    if w != "Done":
        ok(w.startswith(open_tasks.OPEN), "open_tasks accepts %r" % w)

# docs_lint accepts the closed words as a valid status
for w in WORDS:
    ok(docs_lint.TASK_OK.match(w), "docs_lint accepts status %r" % w)

# the pages carry the same word list as the shared definition
def page_words(js_re):
    return set(re.findall(r"[a-z]+(?: scope)?", js_re.split("(", 1)[1].split(")", 1)[0]))
html = (H / "agent-console-docs.html").read_text(encoding="utf-8")
m = re.search(r"function statusBucket.*?\n\}", html, re.S)
body = m.group(0)
ok("withdrawn" in body and "ritirat" in body and "cancel" in body and "dropped" in body, "docs page statusBucket knows the new words")
for page in ("agent-console.html", "agent-console-flow.html", "agent-console-score.html", "agent-console-docs.html"):
    t = (H / page).read_text(encoding="utf-8")
    ok(not re.search(r"!/\^out of scope/i\.test\(", t), "%s has no old out-of-scope-only filter" % page)
    ok("withdrawn|ritirat[oaie]|cancel+ed|dropped" in t, "%s uses the shared word list" % page)
# the page regex, translated, agrees with the Python one on every word
page_re = re.compile(r"^(out of scope|fuori scope|withdrawn|ritirat[oaie]|cancel+ed|dropped)\b", re.I)
for w in WORDS + OPEN_ST:
    ok(bool(page_re.match(w)) == status_words.is_out_of_scope(w), "page regex and Python agree on %r" % w)
print("ALL PASS")
