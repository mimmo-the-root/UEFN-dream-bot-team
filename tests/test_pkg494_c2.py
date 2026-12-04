#!/usr/bin/env python3
import os
import sys
import tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
HOOKS = os.path.join(ROOT, "project-template", "Claude", "hooks")
sys.path.insert(0, HOOKS)

import cod_activity
import relay_lease

fails = []
old_lab = os.environ.get("UEFN_LAB")
old_repo = os.environ.get("UEFN_KIT_REPO")
os.environ.pop("UEFN_KIT_REPO", None)
# a run started by the kit exports its own package/worker/token: the test must not inherit them (environment, not code)
for _k in ("UEFN_PACKAGE_ID", "COD_PACKAGE_ID", "CLAUDE_PACKAGE_ID", "UEFN_RUN_TOKEN", "UEFN_WORKER", "COD_WORKER", "CLAUDE_WORKER", "CLAUDE_SESSION_ID"):
    os.environ.pop(_k, None)

with tempfile.TemporaryDirectory() as lab:
    os.makedirs(os.path.join(lab, "relay", "running"), exist_ok=True)
    with open(os.path.join(lab, "relay", "running", "601-oc.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("worker: opencode\n")
    os.environ["UEFN_LAB"] = lab
    # B-007 (T-698): the package id comes only from the run env, never from "newest file in running/"; a real run exports it.
    os.environ["UEFN_PACKAGE_ID"] = "601-oc"
    row = cod_activity.build_row({"hook_event_name": "PostToolUse", "tool_name": "Read"}, lab, now=1000.0)
    os.environ.pop("UEFN_PACKAGE_ID", None)
    if row.get("worker") != "opencode":
        fails.append("activity row does not carry the worker from the running package")
    cod_activity.renew_leases(lab, {"event": "PostToolUse", "worker": "opencode", "pkg": "601-oc.md"})
    lease = relay_lease.read_lease(lab, "oc-wake.md")
    if int((lease.get("cursor") or {}).get("calls", 0) or 0) < 1:
        fails.append("a tool call did not move the OpenCode wake cursor without a commit or heartbeat")
    if lease.get("state") != "running":
        fails.append("the OpenCode wake lease is not running after activity")

watchdog = open(os.path.join(ROOT, "tools", "watchdog.py"), encoding="utf-8").read()
if 'mtime(os.path.join(lab, "relay", "outbox", "HEARTBEAT-opencode.md"))' in watchdog:
    fails.append("wake freshness still comes from the heartbeat file")
if 'relay_lease.read_lease(lab, "oc-wake")' not in watchdog:
    fails.append("wake freshness does not come from the OpenCode lease cursor")

if old_lab is None:
    os.environ.pop("UEFN_LAB", None)
else:
    os.environ["UEFN_LAB"] = old_lab
if old_repo is not None:
    os.environ["UEFN_KIT_REPO"] = old_repo

if fails:
    print("FAIL test_pkg494_c2")
    for f in fails:
        print(" -", f)
    sys.exit(1)
print("PASS pkg-494 C2: OpenCode wake lease renewed by activity")
