"""T-164: the Product Manager, Director's Cut and Auditor are visible: tools shipped, how-it-runs doc, contract, Architecture nodes with live badges."""
import json
import os
import re
import shutil
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TPL = os.path.join(ROOT, "project-template", "Claude")
sys.path.insert(0, os.path.join(TPL, "hooks"))
import architecture_data as ad


def read(*p):
    with open(os.path.join(ROOT, *p), encoding="utf-8-sig") as f:
        return f.read()


def same(a, b):
    with open(a, "rb") as x, open(b, "rb") as y:
        return x.read().replace(b"\r\n", b"\n") == y.read().replace(b"\r\n", b"\n")


checks = []
SHIPPED = ["pm_routine.py", "pm_queue.py", "auditor.py", "dc_auto.py", "dc_rows.py", "plan_json.py"]
for n in SHIPPED:
    t, k = os.path.join(TPL, "tools", n), os.path.join(ROOT, "tools", n)
    checks.append(("template ships tools/" + n + " identical to the kit tool", os.path.isfile(t) and same(t, k)))

settings = json.load(open(os.path.join(TPL, "config", "kit-settings.json"), encoding="utf-8-sig"))
blob = json.dumps(settings["pipeline"])
checks.append(("pipeline settings have no absolute path", not re.search(r"[A-Za-z]:[\/]|\\|oc-run|(^|[\"' ])/[a-z]", blob.replace("\\\\", "\\"))))

doc = read("docs", "HOW-THE-RELEASE-RUNS.md") if os.path.isfile(os.path.join(ROOT, "docs", "HOW-THE-RELEASE-RUNS.md")) else ""
for role in ("Product Manager", "Director's Cut", "Auditor", "Orchestrator", "Gate", "Integration"):
    checks.append(("how-it-runs names " + role, role in doc))
for f in ("pm_routine.py", "dc_auto.py", "auditor.py", "QUEUE.json", "relay/later"):
    checks.append(("how-it-runs names " + f, f in doc))
checks.append(("how-it-runs names no oc-run path", "oc-run" not in doc))

contract = read("docs", "RELEASE-CONTRACT.md")
checks.append(("contract has a Director's Cut section", re.search(r"^## Director's Cut", contract, re.M) is not None))
sec = contract.split("## Director's Cut", 1)[-1]
for part in ("IN", "OUT", "NEXT", "exchange rule"):
    checks.append(("Director's Cut contract has " + part, part.lower() in sec.lower()))

m = json.load(open(os.path.join(TPL, "hooks", "architecture.json"), encoding="utf-8-sig"))
byid = {n["id"]: n for n in m["nodes"]}
for nid, label in (("pm", "Product Manager"), ("directors_cut", "Director's Cut"), ("auditor", "Auditor")):
    checks.append(("map has node " + nid, nid in byid and label.lower() in byid[nid]["label"].replace(chr(0x2019), chr(39)).lower()))
checks.append(("no two nodes share a cell", len({(n["col"], n["row"]) for n in m["nodes"]}) == len(m["nodes"])))
checks.append(("every node sits inside the grid", all(0 <= n["row"] < m["rows"] for n in m["nodes"])))
checks.append(("the task flow passes through the PM", "pm" in next(f for f in m["flows"] if f["id"] == "task")["steps"]))

tmp = tempfile.mkdtemp()
try:
    cd = os.path.join(tmp, "Claude")
    for sub in ("logs", "relay/inbox", "relay/running", "relay/done", "relay/outbox", "relay/later", "docs"):
        os.makedirs(os.path.join(cd, sub))
    now = int(time.time())
    p0 = ad.payload(cd, now=now)["nodes"]
    for nid in ("pm", "directors_cut", "auditor"):
        checks.append(("badge exists for " + nid + " on an empty project", nid in p0 and bool(p0[nid]["badge"])))
    stamp = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(now - 30))
    with open(os.path.join(cd, "logs", "pipeline-guardian.log"), "w", encoding="utf-8") as f:
        f.write("%s cycle 4 | pm_routine | ok\n%s cycle 4 | dc_auto | ok\n" % (stamp, stamp))
    with open(os.path.join(cd, "relay", "later", "9-x.md"), "w") as f:
        f.write("id: pkg-9\n")
    p1 = ad.payload(cd, now=now)["nodes"]
    checks.append(("PM badge shows the last pass and the waiting count", "ok" in p1["pm"]["badge"] and "1 waiting" in p1["pm"]["badge"]))
    checks.append(("PM is active right after a pass", p1["pm"]["active"] is True))
    checks.append(("Director's Cut badge shows its last pass", "ok" in p1["directors_cut"]["badge"]))
finally:
    shutil.rmtree(tmp, ignore_errors=True)

bad = [n for n, ok in checks if not ok]
for n, ok in checks:
    print(("ok   " if ok else "FAIL ") + n)
print("%d/%d checks passed" % (len(checks) - len(bad), len(checks)))
sys.exit(1 if bad else 0)
