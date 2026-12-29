#!/usr/bin/env python3
"""T-1051: the release status card puts ACTIVE on the release with tasks In progress and counts tasks, not releases.
Runs the page's own functions with node; skips when node is missing."""
import json
import os
import re
import shutil
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PAGE = os.path.join(ROOT, "project-template", "Claude", "hooks", "agent-console-docs.html")
LANGS = ("en", "it", "es-419", "pt-BR", "fr", "de", "ja", "ru", "zh-Hans", "ko")
KEYS = ("docs.taskInProgress", "docs.tasksInProgress")
fails = []


def check(name, cond, detail=""):
    print(("ok    " if cond else "FAIL  ") + name + ((" | " + str(detail)) if (detail and not cond) else ""))
    if not cond:
        fails.append(name)


html = open(PAGE, encoding="utf-8").read()

for lang in LANGS:
    path = os.path.join(ROOT, "i18n", lang, "console.docs.json")
    cat = json.load(open(path, encoding="utf-8")) if os.path.isfile(path) else {}
    check("%s has the two new labels, each with its number" % lang, all("{n}" in str(cat.get(k, "")) for k in KEYS), cat)
check("the page carries the labels in its translatable block", all('data-i18n="%s"' % k in html for k in KEYS))


def function(name):
    start = html.index("function %s(" % name)
    depth, i = 0, html.index("{", start)
    while True:
        depth += {"{": 1, "}": -1}.get(html[i], 0)
        i += 1
        if depth == 0:
            return html[start:i]


node = shutil.which("node")
if not node:
    print("ok    page functions (skipped: node not installed)")
else:
    def state(rows):
        groups = {}
        for release, status in rows:
            groups.setdefault(release, []).append({"status": status})
        script = "\n".join([function("statusBucket"), function("relOrder"), function("releaseState"),
                            "const g = %s;" % json.dumps([{"name": k, "rows": v} for k, v in groups.items()]),
                            "const s = releaseState(g);",
                            "console.log(JSON.stringify({order: s.groups.map(x => x.name), cur: s.cur && s.cur.name, n: s.inProgress}));"])
        out = subprocess.run([node, "-"], input=script, capture_output=True, text=True, timeout=60)
        return json.loads(out.stdout) if out.stdout.strip() else {"error": out.stderr[-300:]}

    seen = state([("P0-R33", "To do"), ("P0-R34", "To do"), ("P0-R36", "In progress - 10%"), ("P0-R36", "In progress - 30%"), ("P0-R35", "Done")])
    check("ACTIVE is the release with tasks In progress, and it is on top",
          seen.get("cur") == "P0-R36" and seen["order"][:3] == ["P0-R36", "P0-R33", "P0-R34"], seen)
    check("the number is the tasks In progress, not the open releases", seen.get("n") == 2, seen)
    idle = state([("P0-R34", "To do"), ("P0-R33", "To do"), ("P0-R32", "Done")])
    check("with nothing In progress the first open release is ACTIVE", idle.get("cur") == "P0-R33" and idle.get("n") == 0, idle)

print("\n%d failed" % len(fails) if fails else "\nall ok")
sys.exit(1 if fails else 0)
