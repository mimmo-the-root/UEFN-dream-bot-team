#!/usr/bin/env python3
"""Tests for tools/release_run.py on temp roadmap/relay fixtures."""
import json
import os
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
TOOL = os.path.join(ROOT, "tools", "release_run.py")
sys.path.insert(0, os.path.join(ROOT, "tools"))
import release_run  # noqa: E402

ok = True


def check(name, cond):
    global ok
    print(("ok   " if cond else "FAIL ") + name)
    ok = ok and bool(cond)


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


ROADMAP = """# Roadmap

## Tasks

| ID | Feature | Status | Acceptance criteria | Priority | Release | Kind | Source |
|---|---|---|---|---|---|---|---|
| T-001 | First task | To do - planned 2026-11-24, executor OpenCode | python -c "print('a')" | P0 | P0-RX | feature | src |
| T-002 | Second task | To do - planned 2026-11-24, executor Cod | python -c "print('b')" | P0 | P0-RX | feature | src |
| T-003 | Third task | To do - planned 2026-11-24, executor OpenCode | python -c "print('c')" | P0 | P0-RX | feature | src |
| T-099 | Other release | To do | python -c "print('z')" | P0 | P0-RY | feature | src |
"""


with tempfile.TemporaryDirectory() as td:
    lab = os.path.join(td, "lab")
    repo = os.path.join(td, "repo")
    os.makedirs(os.path.join(lab, "relay", "inbox"))
    os.makedirs(os.path.join(lab, "relay", "running"))
    os.makedirs(os.path.join(lab, "relay", "done"))
    os.makedirs(os.path.join(lab, "plan"))
    os.makedirs(os.path.join(repo, "tools"))
    os.makedirs(os.path.join(repo, "docs"))
    roadmap = os.path.join(lab, "docs", "ROADMAP.md")
    write(roadmap, ROADMAP)
    write(os.path.join(repo, "docs", "RELEASE-POLICY.md"), "stable only\n## Protected files\n`tools/release_gate.py`.\n")
    # minimal fake task_status
    ts = os.path.join(lab, "Claude", "hooks", "task_status.py")
    write(ts, "import sys\nprint('ok')\nraise SystemExit(0)\n")

    d1 = release_run.run_release("P0-RX", roadmap, lab, repo, os.path.join(lab, "relay", "inbox"), dry_run=True)
    check("creates 3 packages", len(d1["created"]) == 3)
    check("planned 3", d1["planned"] == ["pkg-001", "pkg-002", "pkg-003"])
    check("after chain", [release_run.planned_packages(release_run.release_rows(release_run.parse_rows(ROADMAP), "P0-RX"))[i]["after"] for i in range(3)] == ["", "pkg-001", "pkg-002"])
    # actually write
    d2 = release_run.run_release("P0-RX", roadmap, lab, repo, os.path.join(lab, "relay", "inbox"), dry_run=False,
                                 pm_cmd=[sys.executable, "-c", "print('pm')"],
                                 integrate_cmd=[sys.executable, "-c", "print('ok')"],
                                 gate_cmd=[sys.executable, "-c", "print('ok')"],
                                 task_status_cmd=[sys.executable, ts])
    check("wrote 3", len(d2["created"]) == 3)
    inbox_files = sorted(os.listdir(os.path.join(lab, "relay", "inbox")))
    check("3 inbox files", len(inbox_files) == 3)
    check("names contain task ids", all(("t-001" in inbox_files[0].lower(), "t-002" in inbox_files[1].lower(), "t-003" in inbox_files[2].lower())))
    body = read_text = open(os.path.join(lab, "relay", "inbox", inbox_files[1]), encoding="utf-8").read()
    check("after pkg-001 in second", "after: pkg-001" in body)
    check("worker cod in second", "worker: cod" in body)
    check("worker opencode in first", "worker: opencode" in open(os.path.join(lab, "relay", "inbox", inbox_files[0]), encoding="utf-8").read())
    check("ground rules present", "GROUND RULES" in body and "docs/RELEASE-POLICY.md" in body)
    check("acceptance present", "ACCEPTANCE: python -c \"print('b')\"" in body)

    # idempotent second run
    d3 = release_run.run_release("P0-RX", roadmap, lab, repo, os.path.join(lab, "relay", "inbox"), dry_run=False,
                                 pm_cmd=[sys.executable, "-c", "print('pm')"],
                                 integrate_cmd=[sys.executable, "-c", "print('ok')"],
                                 gate_cmd=[sys.executable, "-c", "print('ok')"],
                                 task_status_cmd=[sys.executable, ts])
    check("second run creates none", len(d3["created"]) == 0)
    check("second run existing 3", len(d3["existing"]) == 3)
    check("inbox still 3", len(os.listdir(os.path.join(lab, "relay", "inbox"))) == 3)

# failing acceptance/gate -> blocked after 3 attempts, never marked Done
with tempfile.TemporaryDirectory() as td:
    lab = os.path.join(td, "lab")
    repo = os.path.join(td, "repo")
    os.makedirs(os.path.join(lab, "relay", "inbox"))
    os.makedirs(os.path.join(lab, "plan"))
    os.makedirs(os.path.join(repo, "tools"))
    roadmap = os.path.join(lab, "docs", "ROADMAP.md")
    write(roadmap, ROADMAP)
    fb = os.path.join(lab, "plan", "FEEDBACK-FROM-COD.md")
    write(fb, "COMMITTED pkg-001 r1/pkg-001 deadbee tests 1/1\n")
    ts = os.path.join(lab, "Claude", "hooks", "task_status.py")
    marker = os.path.join(lab, "done.marker")
    write(ts, "import sys,os\nopen(r'%s','a').write('x')\nprint('ok')\nraise SystemExit(0)\n" % marker.replace("\\", "\\\\"))
    bad_gate = os.path.join(repo, "tools", "bad_gate.py")
    write(bad_gate, "import sys\nprint('EXPECTED:x SAW:y')\nsys.exit(1)\n")
    d = release_run.run_release("P0-RX", roadmap, lab, repo, os.path.join(lab, "relay", "inbox"), dry_run=False,
                                pm_cmd=[sys.executable, "-c", "print('pm')"],
                                integrate_cmd=[sys.executable, "-c", "print('ok')"],
                                gate_cmd=[sys.executable, bad_gate],
                                task_status_cmd=[sys.executable, ts], max_attempts=3)
    check("pkg-001 blocked", any(x["pkg"] == "pkg-001" for x in d["blocked"]))
    check("task_status never marked Done", not os.path.exists(marker))

# CLI smoke
with tempfile.TemporaryDirectory() as td:
    lab = os.path.join(td, "lab")
    repo = ROOT
    os.makedirs(os.path.join(lab, "relay", "inbox"))
    os.makedirs(os.path.join(lab, "plan"))
    roadmap = os.path.join(lab, "docs", "ROADMAP.md")
    write(roadmap, ROADMAP)
    p = subprocess.run([sys.executable, TOOL, "P0-RX", "--roadmap", roadmap, "--lab", lab, "--repo", repo,
                        "--dry-run", "--json"], capture_output=True, text=True)
    check("cli dry-run exit 0", p.returncode == 0)
    data = json.loads(p.stdout)
    check("cli json created 3", len(data["created"]) == 3)

print("PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
