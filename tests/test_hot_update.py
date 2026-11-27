#!/usr/bin/env python3
"""Acceptance tests for hooks/hot_update.py"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

REPO_ROOT = Path(__file__).parent.parent
HOOK = REPO_ROOT / "hooks" / "hot_update.py"

PASSED = 0
FAILED = 0


def check(name, condition):
    global PASSED, FAILED
    if condition:
        PASSED += 1
        print(f"  PASS {name}")
    else:
        FAILED += 1
        print(f"  FAIL {name}")


def make_env(tmp):
    """Create a temp project with hooks and docs skeleton."""
    import shutil
    hooks_src = REPO_ROOT / "project-template" / "Claude" / "hooks"
    hooks_dir = tmp / "Claude" / "hooks"
    shutil.copytree(hooks_src, hooks_dir)
    # Copy hot_update.py specifically
    shutil.copy(REPO_ROOT / "hooks" / "hot_update.py", hooks_dir / "hot_update.py")
    docs = tmp / "Claude" / "docs"
    docs.mkdir(parents=True)
    (docs / "ROADMAP.md").write_text(
        "# ROADMAP\n\n"
        "| T-050 | Task One | To do | P1 | - |\n"
        "| T-051 | Task Two | In progress | P1 | - |\n",
        encoding="utf-8",
    )
    plan = tmp / "Claude" / "plan"
    plan.mkdir(parents=True)
    (plan / "NUDGE.md").write_text(
        "# NUDGE — 2026-11-19\n\n"
        "Release: ibrido-0\n\n"
        "DECISION: hot_update.py writes HOT.md after each task change.\n",
        encoding="utf-8",
    )
    logs = tmp / "Claude" / "logs"
    logs.mkdir(parents=True)
    env = dict(__import__("os").environ)
    env.pop("CLAUDE_PROJECT_DIR", None)
    env["PYTHONIOENCODING"] = "utf-8"
    return hooks_dir, env


def run(hooks_dir, env, args, cwd):
    # Run the hook in the temp directory so it can find the plan/ directory
    result = subprocess.run(
        [sys.executable, str(hooks_dir / "hot_update.py")] + args,
        capture_output=True,
        text=True,
        env=env,
        cwd=cwd,
    )
    return result


def acceptance(tmp, env):
    """T-209: the cache names the next package, holds all five sections and stays under 40 lines."""
    lab = Path(tempfile.mkdtemp()) / "Claude"
    for sub in ("hooks", "relay/inbox", "relay/running", "relay/outbox", "relay/done", "logs", "plan"):
        (lab / sub).mkdir(parents=True, exist_ok=True)
    (lab / "hooks" / "relay_plan.py").write_text(
        "import json; print(json.dumps({'run_now': '338-t-209-hot-cache-resume.md', "
        "'waiting': ['339-next.md: after 338'], 'active': ['337-t-170-a.md'], "
        "'close': [], 'start': []}))\n", encoding="utf-8")
    (lab / "plan.json").write_text(json.dumps({"items": [
        {"id": "T-209", "status": "In progress - 30% - code", "needs_owner": False},
        {"id": "T-208", "status": "Blocked - waiting for owner: editor", "needs_owner": True},
        {"id": "T-207", "status": "To do - planned", "needs_owner": True},
    ]}), encoding="utf-8")
    (lab / "logs" / "task-status.log").write_text("".join(
        "%s T-%03d -> Done gate PASS\n" % ("2026-11-25 10:00:00", n) for n in range(101, 107)), encoding="utf-8")
    (lab / "plan" / "NUDGE.md").write_text(
        "Release: P0-R13\nQUESTION: which model for the next trial?\nDECISION: HOT.md is read at every turn.\n",
        encoding="utf-8")
    r = subprocess.run([sys.executable, str(HOOK), "--lab", str(lab)], capture_output=True,
                       text=True, env=env, cwd=str(lab.parent))
    check("acceptance: hook exits 0 in fake lab", r.returncode == 0)
    hot = lab / "plan" / "HOT.md"
    content = hot.read_text(encoding="utf-8") if hot.exists() else ""
    lines = content.splitlines()
    check("acceptance: HOT.md under 40 lines", 0 < len(lines) <= 40)
    check("acceptance: HOT.md names the next package", "DO NOW: run_now 338-t-209" in content)
    for section in ("Blockers:", "Last 5 closed:", "Rules in force:", "Open questions:", "Tasks in flight:"):
        check("acceptance: section %s" % section, section in content)
    check("acceptance: only the last five closed tasks", "T-102" in content and "T-101" not in content)
    check("acceptance: blocker and open question are carried", "waiting for owner" in content and "QUESTION:" in content)
    worker = REPO_ROOT / "project-template" / "Claude" / "relay" / "OPENCODE-WORKER.md"
    check("acceptance: OpenCode reads the cache at every poll", "plan/HOT.md" in worker.read_text(encoding="utf-8"))


def test_release_and_decision_come_from_the_live_files():
    """Owner 2026-11-25: HOT.md said 'unknown' and 'none' because it read the old plan/NUDGE.md; it must use the orchestrator log and Cod's DECISION lines."""
    sys.path.insert(0, str(REPO_ROOT / "hooks"))
    import hot_update as H
    with tempfile.TemporaryDirectory() as t:
        lab = Path(t) / "Claude"
        (lab / "plan").mkdir(parents=True)
        (lab / "logs").mkdir()
        (lab / "relay" / "inbox").mkdir(parents=True)
        (lab / "logs" / "orchestrator.log").write_text("2026-11-25 14:51:37 release=P0-R12 todo=1\n2026-11-25 15:17:04 release=P0-R13 todo=35 inprog=4\n", encoding="utf-8")
        (lab / "plan" / "FEEDBACK-FROM-COD.md").write_text("- 2026-11-25 10:00 DECISION: old choice\n- 2026-11-25 14:00 DECISION: leave the hook alone, it is informational\n", encoding="utf-8")
        (lab / "plan" / "NUDGE.md").write_text(">>> RELEASE 1 GO\n", encoding="utf-8")
        lines = H.build_lines(lab)
        check("release comes from the orchestrator log", lines[0] == "# HOT.md - P0-R13")
        check("last DECISION line of Cod is shown", any("leave the hook alone" in x for x in lines) and not any("old choice" in x for x in lines))


def main():
    tmp = Path(tempfile.mkdtemp())
    hooks_dir, env = make_env(tmp)

    # Test 1: hot_update.py exits 0
    r = run(hooks_dir, env, [], tmp)
    check("hot_update.py exits 0", r.returncode == 0)

    # Test 2: HOT.md is created
    hot_file = tmp / "Claude" / "plan" / "HOT.md"
    if not hot_file.exists():
        check("HOT.md is created", False)
    else:
        check("HOT.md exists", True)

    # Test 3: HOT.md contains the current release
    if hot_file.exists():
        content = hot_file.read_text(encoding="utf-8", errors="replace")
        check("HOT.md contains release name", "ibrido-0" in content)

    # Test 4: HOT.md has tasks section
    if hot_file.exists():
        content = hot_file.read_text(encoding="utf-8", errors="replace")
        check("HOT.md has tasks section", "Tasks in flight:" in content)

    # Test 5: HOT.md contains last decision
    if hot_file.exists():
        content = hot_file.read_text(encoding="utf-8", errors="replace")
        check("HOT.md contains last decision", "hot_update.py writes HOT.md" in content)

    # Test 6: hot_update.py survives a session restart (just call it again)
    r = run(hooks_dir, env, [], tmp)
    check("hot_update.py can be called twice", r.returncode == 0)

    acceptance(tmp, env)

    test_release_and_decision_come_from_the_live_files()
    print(f"\nPASS test_hot_update: {PASSED}/{PASSED + FAILED} cases")
    return 1 if FAILED else 0


if __name__ == "__main__":
    sys.exit(main())