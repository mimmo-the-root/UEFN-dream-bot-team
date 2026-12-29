#!/usr/bin/env python3
"""T-1052: the kit writes only inside its own folders of a project, and moves what it had misplaced. Temp folders only."""
import os
import sys
import tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "project-template", "Claude", "hooks"))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import model_keeper  # noqa: E402
import tidy_writes  # noqa: E402

fails = []


def check(name, cond, detail=""):
    print(("ok    " if cond else "FAIL  ") + name + ((" | " + str(detail)) if (detail and not cond) else ""))
    if not cond:
        fails.append(name)


def put(root, rel, text="x"):
    path = os.path.join(root, *rel.split("/"))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w", encoding="utf-8").write(text)


def files(root):
    return sorted(os.path.relpath(os.path.join(d, f), root).replace("\\", "/") for d, _s, fs in os.walk(root) for f in fs)


project = tempfile.mkdtemp(prefix="t1052-")
lab = os.path.join(project, "Claude")
os.makedirs(lab)
paths = model_keeper._paths(lab=lab)
outside = [k for k in ("state", "meta") if not os.path.abspath(paths[k]).startswith(os.path.abspath(lab) + os.sep)]
check("the keeper's data of a project is inside Claude", not outside, {k: paths[k] for k in outside})
check("the lab argument given as the project folder means its Claude folder", tidy_writes.claude_lab(project) == lab)
check("a lab that is already Claude is unchanged", tidy_writes.claude_lab(lab) == lab)

for rel in ("data/model-keeper.json", "data/model-listing-meta.json", "plan/FEEDBACK-FROM-COD.md", "relay/lease/123.json",
            "HANDOFF.md", "data/owner-table.csv", "plan/owner-notes.md", "REPORT.md"):
    put(project, rel, rel)
put(project, "Claude/data/model-keeper.json", "newer")
note = tidy_writes.tidy(project)
now = files(project)
check("kit files moved into Claude",
      {"Claude/data/model-listing-meta.json", "Claude/plan/FEEDBACK-FROM-COD.md", "Claude/docs/HANDOFF.md",
       "Claude/_misplaced/relay/lease/123.json"} <= set(now), now)
check("nothing is overwritten: the second copy is parked",
      "Claude/_misplaced/data/model-keeper.json" in now and open(os.path.join(lab, "data", "model-keeper.json")).read() == "newer", now)
check("the owner's files stay where they are", {"data/owner-table.csv", "plan/owner-notes.md", "REPORT.md"} <= set(now), now)
check("the empty relay folder is gone, the folders with owner files stay",
      not os.path.exists(os.path.join(project, "relay")) and os.path.isdir(os.path.join(project, "data")))
check("one line says what moved", "moved" in note and "5" in note, note)
check("a second run does nothing", tidy_writes.tidy(project) == "")

kit = tempfile.mkdtemp(prefix="t1052-kit-")
os.makedirs(os.path.join(kit, "Claude"))
put(kit, "tools/model_keeper.py")
put(kit, "data/model-keeper.json")
check("the kit's own folder is never tidied", tidy_writes.tidy(kit) == "" and os.path.isfile(os.path.join(kit, "data", "model-keeper.json")))

print("\n%d failed" % len(fails) if fails else "\nall ok")
sys.exit(1 if fails else 0)
