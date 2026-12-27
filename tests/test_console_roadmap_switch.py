#!/usr/bin/env python3
"""T-890: in every Roadmap release card the pipeline switch and its label sit right after the task number."""
import os, re, shutil, subprocess, sys, tempfile

PAGE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "project-template", "Claude", "hooks", "agent-console-docs.html")
page = open(PAGE, encoding="utf-8").read()
body = re.search(r"^function rmBody\(k\)\{.*?^\}", page, re.M | re.S).group(0)
JS = r"""
const RM_PER = 12, RMP = {}, RM_ROWS = [[{id: "T-1", status: "To do", feature: "Open title"}, {id: "T-2", status: "Done", feature: "Done title"}]];
const statusBucket = s => /^done/i.test(s) ? "done" : "todo";
const escH = s => String(s);
const pipeSw = id => "[SW " + id + "]";
const pctBar = () => "";
""" + body + "\nprocess.stdout.write(rmBody(0));\n"

fails = []
def check(name, ok):
    print(("PASS " if ok else "FAIL ") + name)
    if not ok:
        fails.append(name)

node = shutil.which("node")
if not node:
    print("SKIP: node not installed")
    sys.exit(0)
with tempfile.TemporaryDirectory() as tmp:
    src = os.path.join(tmp, "t.js")
    with open(src, "w", encoding="utf-8") as f:
        f.write(JS)
    out = subprocess.run([node, src], capture_output=True, text=True, encoding="utf-8", check=True).stdout
check("switch right after the task number, before the title", '<b>T-1</b><span class="rm-sw">[SW T-1]</span>' in out and out.index("[SW T-1]") < out.index("Open title"))
check("done task has an empty switch column, so titles stay aligned", '<b>T-2</b><span class="rm-sw"></span>' in out)
check("switch column as wide as on the tasks page", ".rmtask .rm-sw{flex:none;min-width:132px;" in page and ".tsw-col{width:132px;min-width:132px;" in page)
sys.exit(1 if fails else 0)
