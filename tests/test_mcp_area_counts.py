#!/usr/bin/env python3
"""T-893: each "By area" row of the MCP map shows a count for every colour in its bar (runs the page's own JS in node)."""
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

PAGE = Path(__file__).resolve().parent.parent / "project-template" / "Claude" / "hooks" / "agent-console-skills.html"


def ok(condition, message):
    print(("PASS " if condition else "FAIL ") + message)
    if not condition:
        sys.exit(1)


if not shutil.which("node"):
    print("SKIP node not installed")
    sys.exit(0)

lines = PAGE.read_text(encoding="utf-8").splitlines()
start = next(i for i, line in enumerate(lines) if line.startswith("function ringSvg("))
end = next(i for i, line in enumerate(lines) if line.startswith("function loadMcp("))
areas = [
    {"area": "a.EarlierOnly", "total": 12, "proven": 0, "earlier": 12, "tool_ok": 0, "unverified": 0, "replay": 0},
    {"area": "a.Mixed", "total": 20, "proven": 3, "earlier": 4, "tool_ok": 5, "unverified": 6, "replay": 2},
]
data = {"tool_states": {"total": 32, "proven": 3, "earlier": 16, "answered": 5, "not_tried": 6, "replay": 2, "areas": areas}}
js = "\n".join(["function esc(x){return String(x);}", "var localStorage={getItem:function(){return 'open';}};"]
               + lines[start:end] + ["process.stdout.write(recipeRings(%s));" % json.dumps(data)])
run = subprocess.run(["node", "-"], input=js, capture_output=True, text=True, encoding="utf-8")
ok(run.returncode == 0, "the page functions run: " + run.stderr[-300:])

cells = re.findall(r'<span class="ksub karea-c"[^>]*>(.*?)</span></div>', run.stdout)
ok(len(cells) == 2, "one count cell per area")


def counts(cell):
    return [int(n) for n in re.findall(r"<b[^>]*>(\d+)</b>", cell)]


ok(counts(cells[0]) == [0, 12], "earlier-only area shows 0 proven here and 12 to replay here, got %s" % counts(cells[0]))
ok(counts(cells[1]) == [3, 4, 5, 6, 2], "mixed area shows one count per colour, got %s" % counts(cells[1]))
ok(cells[0].endswith("/ 12") and cells[1].endswith("/ 20"), "each cell still shows the area total")
ok("var(--blue" in cells[0], "counts are written in the colour of their state")
