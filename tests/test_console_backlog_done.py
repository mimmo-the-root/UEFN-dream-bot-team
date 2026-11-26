"""T-234: the console summary line shows the Done rows that live in the Backlog ('N done (+M in Backlog)').
The three open counts and the done count of the planned rows keep their rule. Runs the console's own
functions in node on a fake roadmap (temp dirs only); skips when node is missing."""
import os, re, shutil, subprocess, sys, tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
node = shutil.which("node")
if not node:
    print("ok console_backlog_done (skipped: node not installed)")
    sys.exit(0)
html = open(os.path.join(ROOT, "project-template", "Claude", "hooks", "agent-console-docs.html"), encoding="utf-8").read()

def grab(name):
    m = re.search(r"^function %s\([^\n]*\{[^\n]*\}[ \t]*\r?$" % name, html, re.M)  # one-liner
    if m:
        return m.group(0)
    m = re.search(r"^function %s\(.*?^}" % name, html, re.S | re.M)
    assert m, name + " not found"
    return m.group(0)

assert "function backlogDoneCount(" in html, "backlogDoneCount missing"
assert "in Backlog)" in html, "summary line has no '(+N in Backlog)' text"
roadmap = """## Tasks
| ID | Feature | Status | Priority | Release |
|---|---|---|---|---|
| T-1 | a | Done | High | P0-R1 |
| T-2 | b | In progress | High | P0-R1 |
| T-3 | c | To do | Low | P0-R1 |
| T-4 | d | Blocked | Low | P0-R1 |
| T-5 | e | Done | Low | Backlog |
| T-6 | f | Done | Low | Later |
| T-7 | g | To do | Low | Backlog |
| T-8 | h | Out of scope | Low | Backlog |
"""
js = "\n".join(grab(n) for n in ["isBacklogRow", "statusBucket", "backlogDoneCount"])
js += "\nconst rows = " + "JSON.parse(process.argv[2]);\n"
js += """const planned = rows.filter(r => statusBucket(r.status) !== 'outOfScope' && !isBacklogRow(r));
const c = {active:0, blocked:0, todo:0, done:0}; planned.forEach(r => { c[statusBucket(r.status)]++; });
console.log(JSON.stringify({c, back: backlogDoneCount(rows)}));"""
import json
rows = []
for line in roadmap.splitlines():
    if line.startswith("| T-"):
        p = [x.strip() for x in line.strip("|").split("|")]
        rows.append({"id": p[0], "feature": p[1], "status": p[2], "priority": p[3], "release": p[4]})
d = tempfile.mkdtemp()
try:
    f = os.path.join(d, "t.js")
    open(f, "w", encoding="utf-8").write(js)
    r = subprocess.run([node, f, json.dumps(rows)], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    out = json.loads(r.stdout)
finally:
    shutil.rmtree(d, ignore_errors=True)
assert out["back"] == 2, out
assert out["c"] == {"active": 1, "blocked": 1, "todo": 1, "done": 1}, out
print("ok console_backlog_done")
