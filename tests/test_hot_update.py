#!/usr/bin/env python3
"""Acceptance tests for hooks/hot_update.py"""
import json
import os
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
    import shutil
    hooks_src = REPO_ROOT / "project-template" / "Claude" / "hooks"
    hooks_dir = tmp / "Claude" / "hooks"
    shutil.copytree(hooks_src, hooks_dir)
    shutil.copy(REPO_ROOT / "hooks" / "hot_update.py", hooks_dir / "hot_update.py")
    docs = tmp / "Claude" / "docs"
    docs.mkdir(parents=True)
    (docs / "ROADMAP.md").write_text(
        "# ROADMAP\n\n## Phases\n| Phase | Status |\n|---|---|\n| PH-0 MVP | Done |\n| PH-1 Launch | Active |\n\n"
        "## Tasks\n| ID | Title | Status | Owner | Notes | Release |\n|---|---|---|---|---|---|\n"
        "| T-050 | Task One | To do | - | - | P0-R20 |\n"
        "| T-051 | Task Two | In progress | - | - | P0-R20 |\n",
        encoding="utf-8",
    )
    plan = tmp / "Claude" / "plan"
    plan.mkdir(parents=True)
    (plan / "NUDGE.md").write_text(
        "# NUDGE — 2026-11-19\n\nRelease: ibrido-0\n\nDECISION: hot_update.py writes HOT.md after each task change.\n",
        encoding="utf-8",
    )
    (tmp / "Claude" / "logs").mkdir(parents=True)
    subprocess.run(["git", "init", "-q", str(tmp)], capture_output=True)
    subprocess.run(["git", "-C", str(tmp), "checkout", "-qb", "release/stable-1.124.60"], capture_output=True)
    env = dict(os.environ)
    env.pop("CLAUDE_PROJECT_DIR", None)
    env["PYTHONIOENCODING"] = "utf-8"
    return hooks_dir, env


def run(hooks_dir, env, args, cwd):
    return subprocess.run([sys.executable, str(hooks_dir / "hot_update.py")] + args, capture_output=True, text=True, env=env, cwd=cwd)


def write_relay_plan(hooks_dir, payload_by_worker):
    code = """import json, sys
worker = "cod"
args = sys.argv[1:]
if "--worker" in args:
    i = args.index("--worker")
    if i + 1 < len(args):
        worker = args[i + 1]
payloads = %s
print(json.dumps(payloads.get(worker, {"close":[],"start":[],"run_now":None,"waiting":[],"active":[],"worker":worker})))
""" % (json.dumps(payload_by_worker),)
    (hooks_dir / "relay_plan.py").write_text(code, encoding="utf-8")


def acceptance(tmp, env):
    """T-209/T-297: cache names next package per worker, has required sections, under 40 lines."""
    lab = Path(tempfile.mkdtemp()) / "Claude"
    for sub in ("hooks", "relay/inbox", "relay/running", "relay/outbox", "relay/done", "logs", "plan", "docs"):
        (lab / sub).mkdir(parents=True, exist_ok=True)
    (lab / "docs" / "ROADMAP.md").write_text(
        "# ROADMAP\n\n| T-209 | Hot cache resume | Done | - | - | P0-R20 |\n"
        "| T-297 | Hot cache fix | In progress | - | - | P0-R20 |\n",
        encoding="utf-8",
    )
    (lab / "KIT-VERSION").write_text("1.124.60\n", encoding="utf-8")
    write_relay_plan(lab / "hooks", {
        "cod": {"close": [], "run_now": "338-t-209-hot-cache-resume.md", "waiting": ["339-next.md: after 338"],
                "active": ["337-t-170-a.md"], "start": [], "worker": "cod"},
        "opencode": {"close": [], "run_now": "492-t-293-three-cost-modes-cleanup.md",
                     "waiting": ["494-t-295.md: after 493"], "active": ["489-t-291-model-keeper-fix.md"],
                     "start": ["496-t-297-hot-cache-fix.md"], "worker": "opencode"},
    })
    (lab / "relay" / "running" / "337-t-170-a.md").write_text("worker: cod\n", encoding="utf-8")
    (lab / "relay" / "running" / "489-t-291-model-keeper-fix.md").write_text("worker: opencode\n", encoding="utf-8")
    (lab / "relay" / "inbox" / "499-t-300-should-not-fly.md").write_text("worker: opencode\n", encoding="utf-8")
    (lab / "logs" / "task-status.log").write_text("".join(
        "%s T-%03d -> Done gate PASS\n" % ("2026-11-25 10:00:00", n) for n in range(101, 106)) + "2026-11-25 10:00:07 T-209 -> Done gate PASS\n", encoding="utf-8")
    (lab / "plan" / "NUDGE.md").write_text(
        "Release: P0-R13\nQUESTION: which model for the next trial?\nDECISION: HOT.md is read at every turn.\n",
        encoding="utf-8")
    subprocess.run(["git", "init", "-q", str(lab.parent)], capture_output=True)
    subprocess.run(["git", "-C", str(lab.parent), "checkout", "-qb", "release/stable-1.124.60"], capture_output=True)
    r = subprocess.run([sys.executable, str(HOOK), "--lab", str(lab)], capture_output=True, text=True, env=env, cwd=str(lab.parent))
    check("acceptance: hook exits 0 in fake lab", r.returncode == 0)
    hot = lab / "plan" / "HOT.md"
    content = hot.read_text(encoding="utf-8") if hot.exists() else ""
    lines = content.splitlines()
    check("acceptance: HOT.md under 40 lines", 0 < len(lines) <= 40)
    check("acceptance: release label has current version/release", "1.124.60" in lines[0] and "R20" in lines[0])
    check("acceptance: DO NOW line for Cod", any("DO NOW" in ln and "Cod" in ln and "338-t-209" in ln for ln in lines))
    check("acceptance: DO NOW line for OpenCode", any("DO NOW" in ln and "OpenCode" in ln and ("492-t-293" in ln or "496-t-297" in ln or "489-t-291" in ln) for ln in lines))
    for section in ("Blockers:", "Last 5 closed:", "Rules in force:", "Open questions:", "Tasks in flight:"):
        check("acceptance: section %s" % section, section in content)
    check("acceptance: only the last five closed tasks", "T-102" in content and "T-101" not in content)
    check("acceptance: closed tasks include short title when known", "Hot cache resume" in content)
    check("acceptance: in-flight only from running", "337-t-170-a.md" in content and "489-t-291-model-keeper-fix.md" in content and "499-t-300-should-not-fly.md" not in content)
    check("acceptance: age line present", any("Age:" in ln and "min" in ln for ln in lines))
    worker = REPO_ROOT / "project-template" / "Claude" / "relay" / "OPENCODE-WORKER.md"
    check("acceptance: OpenCode reads the cache at every poll", "plan/HOT.md" in worker.read_text(encoding="utf-8"))


def test_release_and_decision_come_from_the_live_files():
    sys.path.insert(0, str(REPO_ROOT / "hooks"))
    if "hot_update" in sys.modules:
        del sys.modules["hot_update"]
    import hot_update as H
    with tempfile.TemporaryDirectory() as t:
        lab = Path(t) / "Claude"
        for sub in ("plan", "logs", "relay/inbox", "relay/running", "relay/outbox", "relay/done", "docs"):
            (lab / sub).mkdir(parents=True, exist_ok=True)
        (lab / "KIT-VERSION").write_text("1.124.60\n", encoding="utf-8")
        (lab / "docs" / "ROADMAP.md").write_text("| T-001 | Test | Done | - | - | P0-R20 |\n", encoding="utf-8")
        (lab / "logs" / "orchestrator.log").write_text("2026-11-25 14:51:37 release=P0-R12 todo=1\n2026-11-25 15:17:04 release=P0-R13 todo=35 inprog=4\n", encoding="utf-8")
        (lab / "plan" / "FEEDBACK-FROM-COD.md").write_text("- 2026-11-25 10:00 DECISION: old choice\n- 2026-11-25 14:00 DECISION: leave the hook alone, it is informational\n", encoding="utf-8")
        (lab / "plan" / "NUDGE.md").write_text(">>> RELEASE 1 GO\n", encoding="utf-8")
        subprocess.run(["git", "init", "-q", str(lab.parent)], capture_output=True)
        subprocess.run(["git", "-C", str(lab.parent), "checkout", "-qb", "release/stable-1.124.60"], capture_output=True)
        lines = H.build_lines(lab)
        check("release comes from live release/KIT-VERSION", "1.124.60" in lines[0])
        check("last DECISION line of Cod is shown", any("leave the hook alone" in x for x in lines) and not any("old choice" in x for x in lines))


def test_stale_lab_root_hot_not_removed_when_pkg495_pending():
    sys.path.insert(0, str(REPO_ROOT / "hooks"))
    if "hot_update" in sys.modules:
        del sys.modules["hot_update"]
    import hot_update as H
    with tempfile.TemporaryDirectory() as t:
        lab = Path(t) / "Claude"
        for sub in ("plan", "logs", "docs", "relay/inbox", "relay/running", "relay/outbox", "relay/done", "hooks"):
            (lab / sub).mkdir(parents=True, exist_ok=True)
        (lab / "KIT-VERSION").write_text("1.124.60\n", encoding="utf-8")
        (lab / "docs" / "ROADMAP.md").write_text("| T-296 | Final cleanup | To do | - | - | P0-R20 |\n", encoding="utf-8")
        (lab / "relay" / "inbox" / "495-t-296-final-cleanup-dead-code.md").write_text("worker: opencode\n", encoding="utf-8")
        stale = lab / "HOT.md"
        stale.write_text("# stale old hot\n", encoding="utf-8")
        H.write_hot(lab)
        check("stale lab-root HOT.md kept while pkg 495 pending", stale.exists())


def main():
    tmp = Path(tempfile.mkdtemp())
    hooks_dir, env = make_env(tmp)
    r = run(hooks_dir, env, [], tmp)
    check("hot_update.py exits 0", r.returncode == 0)
    hot_file = tmp / "Claude" / "plan" / "HOT.md"
    check("HOT.md exists", hot_file.exists())
    if hot_file.exists():
        content = hot_file.read_text(encoding="utf-8", errors="replace")
        check("HOT.md contains release name", "1.124.60" in content or "R20" in content)
        check("HOT.md has tasks section", "Tasks in flight:" in content)
        check("HOT.md contains last decision", "hot_update.py writes HOT.md" in content)
    r = run(hooks_dir, env, [], tmp)
    check("hot_update.py can be called twice", r.returncode == 0)
    acceptance(tmp, env)
    test_release_and_decision_come_from_the_live_files()
    test_stale_lab_root_hot_not_removed_when_pkg495_pending()
    print(f"\nPASS test_hot_update: {PASSED}/{PASSED + FAILED} cases")
    return 1 if FAILED else 0


if __name__ == "__main__":
    sys.exit(main())
