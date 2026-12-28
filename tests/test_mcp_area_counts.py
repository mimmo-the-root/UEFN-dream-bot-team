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
    {"area": "z.All", "total": 12, "proven": 12, "unverified": 0, "replay": 0},
    {"area": "a.Mixed", "total": 20, "proven": 12, "unverified": 6, "replay": 2},
]
data = {"tool_states": {"total": 32, "proven": 24, "not_tried": 6, "replay": 2, "areas": areas}}
js = "\n".join(["function esc(x){return String(x);}", "var localStorage={getItem:function(){return 'open';}};"]
               + lines[start:end] + ["process.stdout.write(recipeRings(%s));" % json.dumps(data)])
run = subprocess.run(["node", "-"], input=js, capture_output=True, text=True, encoding="utf-8")
ok(run.returncode == 0, "the page functions run: " + run.stderr[-300:])

cells = re.findall(r'<span class="ksub karea-c"[^>]*>(.*?)</span></div>', run.stdout)
ok(len(cells) == 2, "one count cell per area")


G, R = "var(--green,#3ddc84)", "var(--red,#ff6b6b)"
num = lambda v, c: '<b style="color:%s">%d</b>' % (c, v)
O = "var(--amber,#ffb454)"
pct = lambda v, c: ' <b style="display:inline-block;min-width:3.4em;color:%s">%d%%</b>' % (c, v)
areas2 = [("a.Half", 2, 1, 1), ("a.Low", 3, 1, 0), ("a.Most", 200, 199, 0)]
more = json.dumps({"tool_states": {"total": 205, "proven": 201, "not_tried": 3, "replay": 1, "areas": [{"area": a, "total": t, "proven": p, "unverified": t - p - r, "replay": r} for a, t, p, r in areas2]}})
run2 = subprocess.run(["node", "-"], input=js.replace(json.dumps(data), more), capture_output=True, text=True, encoding="utf-8")
cells2 = re.findall(r'<span class="ksub karea-c"[^>]*>(.*?)</span></div>', run2.stdout)
want = [num(12, G) + " / " + num(12, G) + pct(100, G), num(12, G) + " / " + num(2, R) + " / " + num(6, "#9fb0c8") + pct(60, O)]
ok(cells == want, "count and percent: 100 green, 50-99 orange, got %s" % cells)
ok([re.sub(r"^.*(color:[^>]*>\d+%).*$", r"\1", c) for c in cells2] == ["color:%s\">50%%" % O, "color:%s\">33%%" % R, "color:%s\">99%%" % O], "50 orange, under 50 red, never 100 unless all, got %s" % cells2)
ok("var(--green" in run.stdout and "earlier" not in run.stdout, "three states, no earlier state")
names = re.findall(r'<span class="karea-n"[^>]*>(.*?)</span>', run.stdout)
ok(names == ["All", "Mixed"], "areas listed by their shown name, got %s" % names)
